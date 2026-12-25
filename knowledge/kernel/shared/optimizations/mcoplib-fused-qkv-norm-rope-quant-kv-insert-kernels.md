---
type: Optimization
title: 'mcoplib 融合 QKV Norm+RoPE+Quant+KV-Cache 写入：head/token-major 双 tile、wave-64 归约与模型族分派'
description: 'mcoplib@39511c53 原生 C++/CUDA attention-prepare 融合内核审计：fused_rmsnorm_rope_quant_reshape_and_cache 的 head-major（16 lane/head，256 线程）与 token-major（4 lane/head，128 线程，T>=4096 且 rope 对齐）双路径、NeoX 旋转的 shuffle/寄存器配对、bf16/fp8/int8 KV 量化与 V-cache 连续槽 16B/8B 打包（SMEM 18,144 B）；Gemma 零 SMEM in-place/no-pack 内核的 (1+w) 与 512 线程多 head；DeepSeekV4 64-lane 单 wave 交错 RoPE 与 16/64 活跃线程边界；GLM bf16 16-lane cg prepare；Indexer head_dim=256 LayerNorm-bias/RMS + 32 维旋转的 split/direct-QH4/vectorized-rope 切换；qk_rms_norm 的 TPH 4/8/16 自动阈值与环境变量；store_kv v8 纯寄存器 int8 量化拷贝；status draft，无上机复测。'
tags:
- task.optimization
- task.implementation
- task.lookup
- topic.operators
- topic.kv_cache
- topic.quantization
- topic.attention
- topic.data_movement
- topic.precision
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fused-attn-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu#L27-L184
  locator: op/fused_rmsnorm_rope_quant_reshape_and_cache.cu
  role: implementation
- key: fused-attn-kernels2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu#L186-L583
  locator: op/fused_rmsnorm_rope_quant_reshape_and_cache.cu
  role: implementation
- key: fused-attn-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu#L602-L785
  locator: op/fused_rmsnorm_rope_quant_reshape_and_cache.cu
  role: primary
- key: gemma-inplace
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_split_qkv_gemma_rmsnorm_rope.cu#L15-L136
  locator: op/fused_split_qkv_gemma_rmsnorm_rope.cu
  role: implementation
- key: gemma-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_split_qkv_gemma_rmsnorm_rope.cu#L139-L205
  locator: op/fused_split_qkv_gemma_rmsnorm_rope.cu
  role: primary
- key: gemma-no-pack
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu#L16-L161
  locator: op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu
  role: implementation
- key: gemma-nopack-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu#L164-L279
  locator: op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu
  role: primary
- key: dsv4-print-rope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_deepseekv4_qkv_rms_norm_rope.cu#L16-L181
  locator: op/fused_deepseekv4_qkv_rms_norm_rope.cu
  role: implementation
- key: dsv4-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_deepseekv4_qkv_rms_norm_rope.cu#L186-L290
  locator: op/fused_deepseekv4_qkv_rms_norm_rope.cu
  role: primary
- key: glm-prep-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/glm_attention_prepare.cu#L65-L303
  locator: op/glm_attention_prepare.cu
  role: implementation
- key: glm-prep-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/glm_attention_prepare.cu#L305-L349
  locator: op/glm_attention_prepare.cu
  role: primary
- key: indexer-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L20-L270
  locator: op/indexer_norm_rope.cu
  role: implementation
- key: indexer-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L323-L419
  locator: op/indexer_norm_rope.cu
  role: primary
- key: indexer-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L422-L509
  locator: op/indexer_norm_rope.cu
  role: primary
- key: qk-rms-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/qk_rms_norm.cu#L23-L165
  locator: op/qk_rms_norm.cu
  role: implementation
- key: qk-rms-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/qk_rms_norm.cu#L192-L254
  locator: op/qk_rms_norm.cu
  role: primary
- key: store-kv-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/store_kv.cu#L26-L115
  locator: op/store_kv.cu
  role: implementation
- key: store-kv-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/store_kv.cu#L117-L213
  locator: op/store_kv.cu
  role: primary
- key: cmake-ops
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L442-L524
  locator: CMakeLists.txt
  role: supporting
- key: pybind-ops
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/pybind.cpp#L287-L315
  locator: op/pybind.cpp
  role: supporting
aliases:
- mcoplib attention prepare fusion
- fused_rmsnorm_rope_quant_reshape_and_cache
- fused_qk_norm_rope_kcache_tok_kernel
- gemma_fused_rmsnorm_rope_no_pack
- fused_rms_norm_rope_kernel_metax_opt
- FusedAttentionPrepare bf16 128
- indexer_norm_rope packed
- qk_rms_norm_inplace_cuda
- store_kv_cache_kernel_v8
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: prep-kernel-family
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fused-attn-kernel
  - fused-attn-kernels2
  - fused-attn-host
  - gemma-inplace
  - dsv4-print-rope
  - glm-prep-kernel
  - indexer-kernel
  - qk-rms-kernel
  - store-kv-kernel
  - cmake-ops
  note: 8 个 attention-prepare 相关 TU 全部列于 MCOPLIB_EXT_SRC 且无 #if 0 或 NVIDIA 专属门控；host 层分别以 pybind 暴露 9 个入口。融合边界、量化类型与缓存布局见核心结论与表格。
- id: prep-regime-dispatch
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fused-attn-host
  - gemma-inplace
  - gemma-host
  - dsv4-host
  - glm-prep-host
  - indexer-launch
  - qk-rms-dispatch
  - store-kv-host
  note: token-major 需 T>=4096 且 rope_offset/rope pair stride 对齐；Gemma 按 head_dim 64/128/256 选 TPH 8/16/32；Indexer 按 q_heads/T 选 vectorized-rope(512)、packed-rope(4096)、direct-QH4(T<=128)、split(T>=4096)；qk_rms 按 total_heads/norm_head_num 选 TPH 4/8/16 并允许环境变量覆盖；V-cache 按 dtype/num_tokens 选 VST 8/16。
- id: prep-resource-equations
  kind: code
  section: 硬件约束方程与执行时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fused-attn-kernel
  - fused-attn-kernels2
  - fused-attn-host
  - dsv4-print-rope
  - glm-prep-kernel
  - indexer-kernel
  - qk-rms-kernel
  - store-kv-kernel
  note: token-major 128 线程/32 token、head-major 256 线程/16 head、V kernel SMEM 18,144 B、DSV4 64 线程单 wave（head_dim=128 仅 16/64 线程活跃）、GLM 16-lane cg、Indexer 128 线程 8 lane/head、qk_rms 3 组 TPH 与 store_kv 128 线程均给出可核算字节/线程方程。
- id: prep-trick-tradeoffs
  kind: code
  section: Trick 五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fused-attn-kernel
  - fused-attn-kernels2
  - gemma-no-pack
  - dsv4-print-rope
  - indexer-kernel
  - qk-rms-kernel
  - store-kv-kernel
  note: 表内逐项给出省资源类型、代价、数值语义与失效条件；包括寄存器流式 cur/nxt、16B VST 打包、零 SMEM Gemma、DSV4 交错 RoPE 与 MAX_REG 数组 spill 风险、Indexer 权重广播与 split 双 launch、qk_rms 阈值策略、store_kv 乘性 scale 与设备 0 硬编码。
- id: prep-open-questions
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fused-attn-host
  - gemma-inplace
  - dsv4-print-rope
  - glm-prep-host
  - indexer-launch
  - qk-rms-dispatch
  - store-kv-host
  note: 未编译、未上机测量；列出 shuffle mask 宽度、GLM 隐式 head_size=128、DSV4 reg_input 局部内存风险、qk_rms 阈值来源与 store_kv scale 语义等未决项。
---

# mcoplib 融合 QKV Norm+RoPE+Quant+KV-Cache 写入

## 核心结论

- 固定快照 `mcoplib@39511c53` 的 `op/` 下这 8 个 attention-prepare 融合 TU 全部进入默认 `op` 扩展（`mcoplib/CMakeLists.txt:442-524`），未发现 `#if 0` 或 NVIDIA 专属宏门控；它们分别服务 Qwen/Gemma、DeepSeek-V4、GLM、Indexer(DSA) 与 QK-RMSNorm/Store-KV 五条模型族路径。
- `fused_rmsnorm_rope_quant_reshape_and_cache` 把 `q/k RMSNorm(128) + NeoX RoPE(rope_dim=64/128) + 可选 FP8/INT8 量化 + reshape_and_cache` 压成一次 host 调用内的 **2 个 QK kernel + 1 个 V kernel**：QK 在 packed_qkv 原地回写 Q、同时把 K 量化写入 paged K-cache；V 由独立 kernel 经 SMEM 转置写入 V-cache。host 要求 `qk_head_dim==128`、`x==8`、`rope_offset%8==0` 且对齐 shuffle pair stride（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:637-694`）。
- QK 路径有两套 tile：**head-major**（16 lane/head、256 线程=16 head/block，`__launch_bounds__(256,4)`）用 shuffle 距离 `kHalfVec` 交换 RoPE 搭档；**token-major**（4 lane/head、128 线程=32 token/block、`__launch_bounds__(128,8)`）把每个 token 的 norm 头流式过寄存器（`cur[4]/nxt[4]` 双缓冲）且 cos/sin 行每 token 只读一次。切换条件为 `num_tokens>=4096` 且 `rope_offset%(8*4)==0`、`(rope_dim/8/2)%4==0`（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:717-718`）。
- K-cache 量化在 host 端三选一：bf16 直写；FP8 E4M3 先 clamp ±448 再由 `__builtin_mxc_cvt_pk4_f32tof8` 打包（K 用 `__builtin_mxc_rcpf(*k_scale)` 取倒数，V 用 `1.0f/*v_scale`）；INT8 用 `__float2int_rn` 并 clamp 到 `[-127,127]`（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:63-87`、`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:253-254`、`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:472`）。
- Gemma 两个内核（in-place `gemma_fused_rmsnorm_rope` 与分离输出 `gemma_fused_rmsnorm_rope_no_pack`）明确标注 “Zero-Shared-Memory, Multi-Head Block, SREG Caching”：0 B SMEM、512 线程/block、`THREADS_PER_HEAD=head_dim/8`（head_dim 64/128/256 → 8/16/32），Gemma 归一化公式 `x * rsqrt(mean(x^2)+eps) * (1 + w)`，NeoX 旋转用 `shfl_xor(TPH/2)` 交换前后半（`mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope.cu:67-135`、`mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu:85-160`）。
- DeepSeek-V4 的 `fused_rms_norm_rope` 与前面不同：**每 block 固定 64 线程（C500 恰好 1 wave）**，Q 每 head 一个 block、KV 每 token 一个 block；RoPE 只作用于尾部 `qk_rope_head_dim` 维且为交错式（相邻偶/奇实虚部），freqs_cis 以 float2 读入共享内存 `smem_cos/sin[128]`。对 head_dim=128，64 线程×8 元素=512 步长只有前 16 线程参与加载（`mcoplib/op/fused_deepseekv4_qkv_rms_norm_rope.cu:64-116`）。
- 其余三个内核各有清晰契约：`FusedAttentionPrepare` 仅 bf16、16-lane cg 处理一个 head（按索引结构实际按 128 维布线，host 未断言 head_dim==128）；`indexer_norm_rope` 固定 head_dim=256/rotary_dim=16（旋转前 32 维），K 做带 bias 的 LayerNorm、Q 做带 `q_weight_bias` 的 RMSNorm；`qk_rms_norm_inplace_cuda` 只归一化 q+k 不碰 V，`store_kv_cache_cuda_interface` 只做 int8 量化拷贝且用 SMEM 之外的全寄存器 v8 内核。

## Shape-Regime 与分派切换表

| 内核族 / 配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| fused_rmsnorm… QK **token-major**（T≥4096 且 rope 对齐） | Q/K 的 HBM 重读与 cos/sin 重复加载、寄存器压力 | 4 lane/head × 4 vec(16B) = 128 bf16；128 线程=32 token/block；每 lane `cur[4]+nxt[4]`=128 B bf16 + vf 32×fp32 | 每 token 一次读 cos/sin 行；head 循环 `#pragma unroll 1`，下一 head 预取到 `nxt` 与当前 norm/rope 重叠；Q `store_nontemporal` | `tok_major_ok = (rope_offset%(8*4)==0) && ((rope_dim/8/2)%4==0) && (num_tokens>=4096)`（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:717-718`） |
| fused_rmsnorm… QK **head-major**（默认/T<4096/未对齐） | 小 T 时 head 级并行不足；rope 跨 lane 通信 | 16 lane/head × 1 vec(16B)；256 线程=16 head/block；`kRegVec=1`；grid=ceil(T·(Hq+Hkv)/16) | 1D flat head grid 无 token 尾列浪费；16-lane subgroup xor-shuffle 归约；RoPE 搭档用 `exchange_vec(partner, kHalfVec)`（8 或 4 个向量槽）交换 | 非 token-major 即走此分支（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:728-751`） |
| fused_rmsnorm… **V reshape&cache** | V-cache 转置写：[nb,Hkv,D,bs] 行内跨 stride=bs 分散写 | 64 token × 512 线程；SMEM row 宽度 `SP=head_size+8=136` bf16；动态 SMEM **18,144 B** | 两阶段：先按 16B 向量搬 V 到 padded SMEM，再按列 `d` 写 cache；按 VST 连续槽检测（`slot0%VST==0` 且后续连续）打包 16B/8B 写，碎片槽回退标量 | VST：bf16=8；fp8 在 `(T&15)==8 && T<256` 时 8 否则 16；int8=16（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:771-784`） |
| fused_rmsnorm… **RoPE/dtype/batch** | 单 batch 省二分查找；rope_dim 64/128 选交换距离 | `BATCH1=(batch_size==1)`；`batch_size>1` 用 `find_batch_bin` 二分 `accum_q_lens[0..B]` | `pos = cache_lens[b]+(token_id-accum_q_lens[b])`；`slot<0` 跳过 KV 写入但 Q 仍写回 | 见 `mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:96-105`、`:217-223` |
| Gemma in-place / no-pack | 零复用 elementwise，瓶颈为权重/激活加载与 block 调度 | 512 线程/block；`TPH=D/8`；`heads_per_block=512/TPH`（D=128→32 heads/block）；0 B SMEM | 每 head 独立任务；`float4` 16B load x/weight；单条 XOR reduction；NeoX 搭档 `shfl_xor(TPH/2)`；no-pack 的 V head 直接 16B 拷贝 | `head_dim==64/128/256` 分别实例化 `TPH=8/16/32`，其它 D 抛错（`mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope.cu:175-197`） |
| DeepSeek-V4 fused_rms_norm_rope | 单 wave 利用率与共享内存 cos/sin 加载 | 64 线程/block；`VEC_SIZE=8`；`block_stride=64*8=512`；`reg_input[64][8]`；静态 SMEM≈1,044 B | Q：`grid=B*Hq`；KV：`grid=B` 追加在 Q block 之后；16-lane `shfl_down_sync_16` 两级归约（4 groups → 4 values）；shared `s_rms` 广播；末段 `qk_rope_head_dim` 交错旋转 | block id `< B*Hq` 走 Q（`d=head_dim`），否则 KV（`d=kv_dim`）（`mcoplib/op/fused_deepseekv4_qkv_rms_norm_rope.cu:43-59`） |
| GLM `FusedAttentionPrepare` | 无 SMEM 的逐 head 归一化+旋转；bf16 精度链 | 512 线程；`cg_size=16`；32 个 16-lane cg/block；grid=ceil(T·Hq/32) | 每个 cg 负责 1 个 (token,head)；一次 load 进寄存器算 RMS；4 个 16B 块（每块 2 bf16/lane）做 norm+weight+NeoX 旋转；K 仅当 `head_idx<num_kv_heads` 复用同 cg | 仅 bf16（host `TORCH_CHECK`），`rot_dim=int(head_dim*partial_rotary_factor)`（`mcoplib/op/glm_attention_prepare.cu:320-342`） |
| Indexer `indexer_norm_rope` | 长上下文 Q/K 归一化+前 32 维旋转；Q/K 任务不均衡 | head_dim=256；8 lane/head × 32 elem（4×16B）=256；128 线程=16 head/block（2 waves）；`kHeadsPerBlock=16` | `ldg_b128_reg_async` 4 次输入 load 后 `arrive_gvmcnt(4)` 与 weight load 重叠；Q 仅 `(local_head&7)==0` 读 weight 后 64-lane `shfl_sync` 广播；rope 向量化时 lane0/1 各读 8 bf16 两半，xor2 分发给 lane2/3 | 自动：`use_vectorized_rope = q_heads==16 && T>=512`；`use_packed_rope_values = q_heads==16 && T>=4096`；`direct_qh4 = q_heads==4 && k_heads==1 && T<=128`；`split = T>=4096 && k_heads==1 && q_heads∈{4,16}`（`mcoplib/op/indexer_norm_rope.cu:335-336`、`:385-418`） |
| `qk_rms_norm_inplace_cuda` | 小/大 total_heads 的头级并行与每 lane 向量数权衡 | 3 组：TPH=4→32 head/block（128 线程=2 waves，4 vec/lane=64B R/W）；TPH=8→8 head/block（64 线程=1 wave，2 vec）；TPH=16→4 head/block（64 线程=1 wave，1 vec） | flat 1D `total_heads=tokens*(Hq+Hkv)`；bf16 紧凑寄存器 + fp32 weight；`subgroup_all_reduce_sum<TPH>` 全在 16-lane 子组内；`__builtin_mxc_rcpf(sqrtf(ss/128+eps))` | 环境变量 `MCOPLIB_QK_RMS_NORM_THREADS_PER_HEAD=auto/4/8/16` 静态缓存优先；auto 阈值见下（`mcoplib/op/qk_rms_norm.cu:208-253`） |
| `store_kv_cache_cuda_interface` | 纯拷贝无复用；decode 启动块数浪费 | `VEC_N=8` → 16B load + 8B int8 store/thread；threads=`Hkv*D/8`（kv=8,D=128→128）；grid=(B,1,min(sm_count*32,T)) | 每 block 绑一个 batch；`t` 沿 `gridDim.z` 跨 q_len 循环；每线程一次性预载自己 8 维的 k/v scale 到寄存器；无 SMEM、无 syncthreads | 仅 Half/BF16 输入；`gridz` 随 `packed_qkv.size(0)` 截断（`mcoplib/op/store_kv.cu:158-171`） |

- `qk_rms_norm` auto 阈值精确顺序（`mcoplib/op/qk_rms_norm.cu:229-253`）：`24576 <= total_heads < 98304` → TPH=8；否则 `norm_head_num>=32 && total_heads<4096` → TPH=8；否则 `norm_head_num>=32 && total_heads<8192` → TPH=16；否则 `norm_head_num<32 && total_heads<256` → TPH=16；其余 → TPH=4。
- Indexer 的 `direct_qh4` 特化把 16 个 local head 槽中 15 个用于 3 个 token（每 token 5 个槽：4×Q + 1×K），blocks=`ceil(T/3)`；`direct_qh16` 仅用于 Q-only 且 `q_heads==16`，每 block 恰一个 token 的 16 个 Q head（`mcoplib/op/indexer_norm_rope.cu:66-89`、`:378-392`）。
- 注册面：`op/pybind.cpp` 暴露 `fused_rms_norm_rope`、`gemma_fused_rmsnorm_rope`、`gemma_fused_rmsnorm_rope_no_pack`、`fused_rmsnorm_rope_quant_reshape_and_cache`、`FusedAttentionPrepare`、`indexer_norm_rope{,_out,_packed_}`、`qk_rms_norm_inplace_cuda`、`store_kv_cache_cuda_interface`（`mcoplib/op/pybind.cpp:112-160`、`:287-315`）。

## 硬件约束方程与执行时序

按 [c500 硬件卡](../../../metax/hardware/guides/c500.md) 的口径：AP 有 2048 threads（4 PEU×8 waves×64）、64 KiB shared、每 wave 上限 256 MTREG/104 STREG，并保守使用 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（`c500.md:178`，`streg=104` 时得 7 waves/PEU，低于硬件 8 waves，需编译器占用率报告确认）。本项目所有 block 均按 64-lane wave 为最小调度单元：64 线程=1 wave、128 线程=2 waves、256 线程=4 waves、512 线程=8 waves；每 PEU 8 waves、AP 共 4 PEU×8=32 waves（2048 threads），512 线程 block=8 waves 占满单 PEU；任何 `__launch_bounds__` 的 minBlocks 目标都要按此上限复核。

**字节/线程方程（可复算）**

- **fused_rmsnorm… token-major**：每 head 128 bf16 = 4 lane × 4 vec × 8 bf16；寄存器驻留 `cur[4]+nxt[4]` = 8×16 B = **128 B/lane**（32 个 32-bit 寄存器）另加 `vf[4][8]`=32 fp32 暂存；cos/sin 每 token `kPairStride` 个 `float[8]`（rope_dim=128 时 2 个，64 时 1 个）共 64 B～128 B。block=128 线程=2 waves，8 blocks/AP 目标=16 waves，超过单 AP 8 waves 硬件上限，实际驻留由寄存器/调度决定（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:38-48`）。
- **fused_rmsnorm… head-major**：每 head 128 bf16 = 16 lane × 1 vec(16 B)；每 thread 16 B 读 + 16 B 写（Q）或 16 B→8/16 B 量化写（K，bf16/fp8/int8 分别 16/8/16 B）；block=256 线程=4 waves；grid=`ceil(T·(Hq+Hkv)/16)`。
- **fused_rmsnorm… V kernel**：`SP = 128 + 8 = 136` bf16；SMEM = `64×136×2`（17,408 B 数据）+ `64×8`（s_slot int64）+ `(64/8)×(2×8+4)`（s_blk/s_off/s_ctg =160 B）+ 64 B 余量 = **18,144 B**（`mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:481-490`、`:721-726`）。64 tokens × 128 维 = 16 B/token 的连续槽打包后每 chunk 列一次 `uint4`(VST=16) 或 `uint2`(VST=8) 写，写粒度从 VST×1 B 提升到 8/16 B。
- **Gemma**：每 head 128 bf16 = 16 lane × 8 bf16（1×float4）；每 lane 还需 weight 16 B、cos 16 B、sin 16 B 共 3×16 B 额外 load；SMEM=0；block=512 线程=8 waves（`mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope.cu:58-135`）。
- **DeepSeek-V4**：`NUM_THREADS=64`、`VEC_SIZE=8`、`block_stride=512`；静态 shared = `sm_sum[4]`(16 B)+`s_rms`(4 B)+`smem_cos[128]+smem_sin[128]`(1,024 B) ≈ **1,044 B**。活跃线程数 = `ceil(d / 8)` 被 64 截断：head_dim=128 → **16/64 线程（25%）**；kv_dim=576 → 64/64 线程（其中 8 线程做第 2 轮 load）。`float reg_input[64][8]` 声明为 64×8=512 float = **2,048 B/thread**，若编译器因运行期下标 `k` 放入 local memory 将产生显著 spill（静态源码风险，未用 ptxas 验证）（`mcoplib/op/fused_deepseekv4_qkv_rms_norm_rope.cu:64-116`）。
- **GLM prepare**：`cg_size=16`、block=512 → 32 cg/block；每个 cg 覆盖 `16 lane × 8 bf16 = 128` 维（1 次 16B load qkv + 1 次 16B load weight），旋转按 4 个 2-elem 块、每块 `compute_sin_cos` 原位计算 `powf(base, 2*emb_pos/rotary_dim)`；隐含 head_size=128（源码未检查 head_size，仅按 16×8 布局读取）（`mcoplib/op/glm_attention_prepare.cu:215-303`）。
- **Indexer**：`kElemsPerLane=256/8=32`、`kChunksPerLane=4`；每 lane 4×16B=64 B 输入 + 4×16B weight + 4×16B 输出；block=128 线程=2 waves；reduction 用 `shfl_xor width=8` 只 3 步（offset 4,2,1）。K LayerNorm 方差用 `E[x²]-E[x]²`（而非两遍中心化），Q 跳过 sum 仅算 sum_sq；Q/K 旋转前都把 fp32 值经 `convert_fp32_to_fp16_rn<bf16>` 或 `convert_2fp32_to_2fp16_rn` 舍入回 bf16 再与 bf16 cos/sin 乘加（`mcoplib/op/indexer_norm_rope.cu:133-258`）。
- **qk_rms_norm**：每 head 16 个 16B vec；TPH=4 → `kRegVec=4`（64 B/lane），TPH=8 → 2（32 B），TPH=16 → 1（16 B）；block 大小 128/64/64 对应 2/1/1 waves；`__launch_bounds__(TPH*HPB, 8)` 对 64 线程块即要求 8 blocks/AP=8 waves，处于 104 STREG 保守公式的 7 waves 上限之外，实际能否满足 8 需占用率报告确认（`mcoplib/op/qk_rms_norm.cu:32-38`、`:95-165`）。
- **store_kv**：每线程 N=8 维 = 16 B load（uint4）+ 8 B int8 store（int64）；每 token 行 128 维 → 16 线程；kv=8 → 128 threads/block=2 waves；gridz 上限 `sm_count*32`，对 104 AP 主机为 3,328 blocks（远大于 tokens 时按 T 截断）（`mcoplib/op/store_kv.cu:74-114`、`:158-171`）。

**执行流（token-major QK 流式与 V 两阶段）**

```
token-major QK (grid: ceil(T/32), block: 128 = 32 groups x 4 lanes)
  group g -> token = bx*32 + g;  pos = B==1 ? cache_lens[0]+token
                                         : cache_lens[b] + (token - accum_q_lens[b])
  lane l (0..3):  load cos/sin row once -> cos_vec[kPairStride], sin_vec[kPairStride]
  load_head(0, cur)                                  // 4 x 16B bf16 per lane
  for h in 0..norm_head_num-1:
      if h+1 < norm_head_num: load_head(h+1, nxt)    // 与当前 head 计算重叠
      ss = sum(cur^2); subgroup_all_reduce_sum<4>(ss) // xor 2,1 (width16 硬件子组内)
      inv_rms = rcpf(sqrt(ss/128 + eps))
      vf = float(cur) * inv_rms * weight[lane + r*4]  // Q/K 共享同一 pack 模式
      NeoX pair: (r_lo, r_hi=r_lo+kPairStride) 全在同 lane 寄存器内
          x' = x*cos - y*sin ; y' = y*cos + x*sin
      if is_q:  store_nontemporal(...)  // 回写 packed_qkv
      else if slot>=0: store_k_vec(...) // bf16 / fp8(pack4) / int8，K 用 rcpf(k_scale)
      cur = nxt

V kernel (grid: (Hkv, ceil(T/64)), block: 512, smem: 18,144 B)
  load slot_mapping[64] -> s_slot
  load V tile [64 x 128 bf16] -> smem[t*136 + d]     // pad 8 bf16 避 bank 冲突
  sync
  for each column chunk c: 检测 VST 个连续 slot (aligned & consecutive)
      s_ctg[c]=1 -> 按 d 跨 token 取 SMEM 列 -> pack uint4/uint2 -> 一次写 cache
      s_ctg[c]=0 -> 逐 slot 标量 quant_one 写入（slot<0 跳过）
```

## Trick 五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| token-major QK 寄存器流式 `cur/nxt` + 每 token 一次 cos/sin 行 | 省 Q/K 的头重读与 cos/sin 重复加载（每 token Hq+Hkv 次→1 次），省 shuffle 搭档交换 | 要求 `T>=4096` 且 rope_offset/rope pair 整除以 4 整除；block 仅 128 线程=2 waves；寄存器占用比 head-major 高（cur+nxt+vf） | sum 改为 4-lane xor 归约，浮点加法树与 16-lane 版本顺序不同（ulp 级差异）；其余公式与 head-major 相同 | T<4096、rope_offset 非 32 对齐或 rope_dim/kVec/2 非 4 倍数时退回 head-major；小 T 下寄存器压力得不偿失 | kernel/tile |
| head-major shuffle RoPE 搭档交换（`exchange_vec` width=16） | 省 SMEM（0 B）与 barrier；单 vec/lane 寄存器最少 | 每 lane 仅 1 个 16B vec；`static_assert(kHalfVec/16 == 0)` 限制 rope_dim=64/128；交换 4 个 int32 | 搭档值以 packed bf16 交换，即先舍入 bf16 再旋转（`pack_vec(vf)`），与 fp32 旋转存在 bf16 舍入差 | rope_dim>128 或 16 lane 不能覆盖单个 head 时不可用 | warp shuffle |
| V-cache 连续槽 VST=16/8 打包写 | 省 8/16× 写事务；16B `uint4`（FP8/INT8 VST=16）或 8B `uint2`（VST=8）对齐写 | 需 `slot0%VST==0` 且连续 VST 个 slot；FP8 在 `(T&15)==8` 且 `T<256` 时降级 VST=8 只写 8B | 量化公式一致：fp8 clamp ±448 + `cvt_pk4_f32tof8`；int8 float2int_rn clamp ±127；bf16 无量化 | 碎片化 slot（非连续/负槽/错位）走标量逐 slot 写，且每 token 列循环重复取 s_slot | memory layout |
| Gemma 零 SMEM 多 head block + 单次 `shfl_xor(TPH/2)` | 省 SMEM 与 `__syncthreads`；512 线程铺满并行头任务 | 每 head 都重读 weight；要求 head_dim∈{64,128,256}；块内 32/64/16 heads 任务 | Gemma `(1+w)` 乘子；norm 在 fp32 计算并保持 float `normed[8]`，旋转后 cast 到 scalar_t 写回；in-place 版本 Q/K 共用同一 `weight` 张量，no-pack 分别用 `q_weight/k_weight` 且 V 直接 16B 拷贝 | head_dim 非 3 值直接 TORCH_CHECK；32-bit `__shfl_xor_sync(0xffffffff)` 在 64-lane wave 下的 mask 语义未上机验证 | kernel |
| DeepSeek-V4 64 线程单 wave + 共享 cos/sin table + 两级 16-lane 归约 | 静态 SMEM≈1,044 B；block 1 wave 最小调度；cos/sin 每 head block 只读 128 个 float2 | head_dim=128 时仅 16/64 线程参与 load/norm/write；`reg_input[64][8]` 有 2 KB/thread local memory 风险；无 `__launch_bounds__` | RMS `rsqrtf(ss/d+eps)`；RoPE 仅尾部 `qk_rope_head_dim` 交错对，实部 `x*c-y*s`、虚部 `y*c+x*s`；weight 可选 | kv_dim 远大于 512 时线程轮数增加；head_dim=128 的 Q 路径 75% lane 空闲，属延迟/吞吐负优化 | block/wave |
| GLM bf16 16-lane cg 融合 RMS+NeoX（零 SMEM） | 省 SMEM/barrier；每 cg 独立 head 无跨组通信 | 仅 bf16；隐含 head_size=128（16 lane×8）；`apply_rotary_embedding` 二次 load+compute per element 的 sin/cos | 精度链最短但阶梯多：`bf_chunk[i] = bf16(float(x)*rms) * w` 先 bf16 舍入再乘 bf16 weight，随后以 bf16 做 `x*cos-y*sin`，且 `compute_sin_cos` 用 `powf(base,2*emb_pos/rotary_dim)`+`cosf/sinf` 实时算表 | head_size≠128 会静默只覆盖前 128 维；partial_rotary_factor 产生的 rot_dim 与 2 对齐时按 `embed_dim=rot_dim/2` 工作；非 bf16 直接拒绝 | kernel/精度 |
| Indexer split Q-only/K-only + 权重广播（`local_head&7==0` 加载 + width=64 `shfl_sync`） | Q-only 省 sum 归约；每 8 个 head 只 1 个加载 Q weight（load 量降 8×）；split 让 Q/K 各自按任务量排布 | 广播假设 64 线程 wave 内同 wave 的 head 0..7/8..15 共享同一 `lane` 源；`q_heads!=16` 或 `T<4096` 不触发 split；split 增加第二次 launch | K 用 LayerNorm（含 mean 与 `k_bias`，方差 `E[x²]-E[x]²`），Q 用 RMS（`q_weight_bias` 加在 weight 上）；旋转前强制 bf16 舍入（packed 路径用 `convert_2fp32_to_2fp16_rn`） | 小 T（<512）退化为标量 cos/sin 逐元素读；`direct_qh4` 仅 T<=128 且 4Q+1K；q_heads!=16 时 vectorized/packed 均不可用 | launch/算法 |
| qk_rms TPH 4/8/16 自适应 + 环境变量覆盖 | 按头数匹配每 lane 向量数与 block 波数，避免大 head 数下 lane 冗余或小 head 数下 block 过碎 | 环境变量首调用静态缓存；`__launch_bounds__(…,8)` 需占用率报告确认；权重 fp32 需 2× 带宽（相对 bf16 weight） | 全 fp32 累加平方和，`__builtin_mxc_rcpf(sqrtf(ss/128+eps))`，输出 `bf16(float(x)*inv_rms*float(w))`；不做 LN mean/bias | 强制 4/8/16 与 shape 不匹配可能降低占用或增加尾波；`qk_head_dim!=128` 拒绝 | host dispatch |
| store_kv v8 尺度预载 + 无 SMEM 拷贝 | 省 SMEM 与 `__syncthreads`；scale 每线程只读 8 个 float 且跨 token 复用 | 仅 int8 目的（`int8_t` cache）；仅 Half/BF16 输入；gridz 上限 `sm_count*32`；`sm_count` 读设备 0 硬编码 | 直接 `float_to_int8_rn(float(x) * scale[d])`，scale 为**乘性**因子（与 fused 路径 `vf * rcpf(k_scale)` 的除性语义相反，调用方需传不同口径的 scale） | q_len 很小时 `gridz=min(sm*32,T)` 造成部分 AP 空闲；hidden/head_dim 非 8 倍数时线程数 `Hkv*D/8` 截断丢维（host 未检查 D%8） | kernel/语义 |

## 源码证据（固定 HEAD）

固定快照 `maca-deepdive-mcoplib-39511c53`，仓库 `mcoplib`，完整修订 `39511c53f37e309128284b5fd0097cbe3ee721de`（GitHub `https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/<path>#L<s>-L<e>`）。下表范围均按该修订逐行核对。

| 文件（repo/path:start-end） | 固定 SHA | 关键内容 |
|---|---|---|
| `mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:27-184` | 39511c53f37e309128284b5fd0097cbe3ee721de | kHeadDim=128/kVec=8/token-major 常量、FP8/INT8 打包、subgroup 归约、`store_k_vec` |
| `mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:186-583` | 39511c53f37e309128284b5fd0097cbe3ee721de | token-major/head-major QK kernels、V reshape&cache kernel 与 SMEM 布局 |
| `mcoplib/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu:602-785` | 39511c53f37e309128284b5fd0097cbe3ee721de | host 校验、tok_major_ok、VST 与 dtype 分派 |
| `mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope.cu:15-205` | 39511c53f37e309128284b5fd0097cbe3ee721de | Gemma in-place kernel（零 SMEM，TPH=head_dim/8，(1+w)，NeoX） |
| `mcoplib/op/fused_split_qkv_gemma_rmsnorm_rope_no_pack.cu:16-279` | 39511c53f37e309128284b5fd0097cbe3ee721de | Gemma 分离 Q/K/V 输出 kernel 与 V 直接拷贝 |
| `mcoplib/op/fused_deepseekv4_qkv_rms_norm_rope.cu:16-290` | 39511c53f37e309128284b5fd0097cbe3ee721de | 64 线程单 wave 内核、两级 16-lane 归约、交错尾部 RoPE、host 校验 |
| `mcoplib/op/glm_attention_prepare.cu:65-349` | 39511c53f37e309128284b5fd0097cbe3ee721de | 16-lane cg RMS+NeoX rotary、bf16 精度链、FusedAttentionPrepare host |
| `mcoplib/op/indexer_norm_rope.cu:20-270` | 39511c53f37e309128284b5fd0097cbe3ee721de | head_dim=256/rotary=16、K LayerNorm+Q RMS、向量/packed RoPE、Q-only 权重广播 |
| `mcoplib/op/indexer_norm_rope.cu:323-509` | 39511c53f37e309128284b5fd0097cbe3ee721de | direct-QH4/direct-QH16/split 分派、packed_ 与 out 入口 |
| `mcoplib/op/qk_rms_norm.cu:23-254` | 39511c53f37e309128284b5fd0097cbe3ee721de | TPH 4/8/16 三组参数、env override、auto 阈值表 |
| `mcoplib/op/store_kv.cu:26-213` | 39511c53f37e309128284b5fd0097cbe3ee721de | v8 无 SMEM int8 量化拷贝、scale 预载、gridz 策略与 host 接口 |
| `mcoplib/CMakeLists.txt:442-524` | 39511c53f37e309128284b5fd0097cbe3ee721de | `op` 扩展源列表与 MACA 编译参数/offload 架构 |
| `mcoplib/op/pybind.cpp:287-315` | 39511c53f37e309128284b5fd0097cbe3ee721de | 融合入口的 Python 绑定 |

## 未决问题与验证边界

- 本卡纯静态阅读固定 HEAD，**未在 C500/C550/C600-U 上编译或跑单测**；仓内存在 `unit_test/test_op_fused_rmsnorm_rope_quant_reshape_and_cache.py`、`unit_test/test_deepseekv4_qkv_rms_norm_rope.py`、`unit_test/test_fused_split_gemma_rmsnorm_rope.py`、`unit_test/test_split_gemma_rmsnorm_rope_no_pack.py`、`unit_test/test_glm_attention_prepare.py`、`unit_test/test_indexer_norm_rope.py`、`unit_test/test_op_qk_rms_norm_inplace_cuda.py`、`unit_test/test_store_kv.py` 等测试文件，但本卡未执行，不声称精度或性能结论。
- **shuffle mask 宽度未验证**：Gemma 两内核用 `__shfl_xor_sync(0xffffffff, ...)`（32-bit mask、未显式给 width），qk_rms/fused_rmsnorm/indexer 则显式用 64-bit mask + width 16 或 width 8。MACA wave=64 下 32-bit mask 的设备语义（是否只激活低 32 lane）必须上机核对；若语义按 64 线程 wave 生效，半 wave 线程可能被 mask 掉。
- **GLM head_size 隐式 128**：`rms_norm_func_one_load` 每 lane 只读一个 `vec_size=8` 向量、16 lane 共 128，`apply_rotary_embedding` 用 `vec_size/4=2` 的四分之一块；host 只检查 bf16/positions/num_kv_heads<=num_heads，没有 `head_dim==128` 断言，head_dim≠128 时的行为（截断还是越界）未验证。
- **DeepSeek-V4 局部内存/活跃 lane**：`reg_input[64][8]` 在运行期下标下的实际寄存器分配与 local memory spill 未知；head_dim=128 时 16/64 线程活跃的效率损失与是否值得改为 16 线程 block/更小 MAX_REG 未测；2D q 形态硬编码 `head_dim=64` 的分支也需调用方保证。
- **数值语义**：`Normalize` 的累加顺序（head-major 16-lane xor、token-major 4-lane xor、qk_rms 16-lane subgroup）之间仅浮点结合序差异；GLM 在 weight 乘法前把归一化结果舍入 bf16，Indexer 在旋转前把 fp32 舍入 bf16，均与「全 fp32 中间态」参考实现存在系统性 bf16 舍入差，若对精度有严格阈值需跑对照测试。
- **store_kv 语义与多卡假设**：`store_kv.cu` 对 `k_scale/v_scale` 做乘法而 fused 路径对 `k_scale` 取倒数，二者接口口径不同；host 用 `cudaDeviceGetAttribute(..., 0)` 固定查询设备 0 的 SM 数，多卡进程需确认；`threads=(kv_head_num*head_dim)/8` 未断言 head_dim%8==0。
- **qk_rms 阈值**：`24576/98304/4096/8192/256` 等分档无注释给出测量依据，是否来自 C600-U 还是 C500 未说明；`__launch_bounds__(…, 8)` 与 c500 保守 7 waves/PEU 上限的冲突需 `ptxas`/占用率报告确认。
- 性能未测：未测各 kernel 的吞吐、带宽、HBM/L2 命中、寄存器数或 SM 占用；本卡不提供任何加速比外推。
