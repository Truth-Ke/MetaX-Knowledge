---
type: Guide
title: 'mcoplib.lmdeploy 原生 MACA 算子：3 个绑定入口、32N/普通 paged attention 双路径、KV 布局契约与未绑定/死代码边界'
description: 'mcoplib@39511c53 的 lmdeploy 兼容扩展（mcoplib.lmdeploy）源码审计：CMake 4 源文件；pybind 仅暴露 paged_attention_v1、lmdeploy_rotary_embedding、reshape_and_cache_new；paged attention 分 WARP_SIZE=32 普通路径（80/96/112/120/192）与 MXWARP_SIZE=64 32N 路径（64/128/256/576），含 head/block 分派与 SMEM 方程；reshape_and_cache_new 的 auto-only、MLA 跳过 V、float4 8 元素优化与 K[nb,H,D/x,block,x]/V[nb,H,block,D] 布局；rotary 的 NeoX/GPT-J 标量实现与 cos/sin 行 stride 2*embed_dim；静态覆盖缺口与未绑定/死代码（v2、batched_rotary、swap/copy_blocks、page_reshape_kv_cache）；status draft，无上机复测。'
tags:
- task.implementation
- task.lookup
- task.validation
- topic.operators
- topic.kv_cache
- topic.attention
- topic.compilation
- topic.runtime
- topic.precision
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
aliases:
- mcoplib.lmdeploy 扩展
- lmdeploy paged_attention_v1 MACA
- lmdeploy reshape_and_cache_new 布局
- lmdeploy_rotary_embedding NeoX/GPT-J
- paged_attention_kernel_32N
- lmdeploy 扩展未绑定算子
sources:
- key: attn-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/attention/attention_kernels.cu#L1-L1722
  locator: op/lmdeploy/ops/attention/attention_kernels.cu
  role: implementation
- key: cache-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/cache_kernels.cu#L1-L390
  locator: op/lmdeploy/ops/cache_kernels.cu
  role: implementation
- key: pos-enc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/pos_encoding_kernels.cu#L1-L237
  locator: op/lmdeploy/ops/pos_encoding_kernels.cu
  role: implementation
- key: pybind
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/pybind.cpp#L1-L49
  locator: op/lmdeploy/ops/pybind.cpp
  role: primary
- key: cache-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/cache.h#L1-L26
  locator: op/lmdeploy/ops/cache.h
  role: header
- key: lm-ops-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/lm_ops.h#L1-L28
  locator: op/lmdeploy/ops/lm_ops.h
  role: header
- key: cuda-compat
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/cuda_compat.h#L1-L57
  locator: op/lmdeploy/ops/cuda_compat.h
  role: header
- key: dispatch-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/dispatch_utils.h#L1-L31
  locator: op/lmdeploy/ops/dispatch_utils.h
  role: header
- key: reduction-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/reduction_utils.cuh#L1-L95
  locator: op/lmdeploy/ops/reduction_utils.cuh
  role: header
- key: cmake-lmdeploy
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L139-L439
  locator: CMakeLists.txt
  role: constraint
- key: setup-module
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/setup.py#L828-L835
  locator: setup.py
  role: primary
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: lmdeploy-module-contract
  kind: declaration
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - pybind
  - cmake-lmdeploy
  - setup-module
  - cache-kernels
  - attn-kernels
  - pos-enc
  - cache-h
  - lm-ops-h
  note: mcoplib.lmdeploy 由 CMake 目标 lmdeploy 构建 4 个源文件；pybind 仅注册 3 个 op；v2/batched_rotary/copy/swap 等定义或声明但未绑定；page_reshape_kv_cache 无操作。
- id: lmdeploy-regime-dispatch
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - attn-kernels
  - cache-kernels
  - pos-enc
  - pybind
  - cmake-lmdeploy
  note: v1 按 head_size 选 32N（64/128/256/576）或普通（80/96/112/120/192），block_size 仅 8/16/32；v2 头部列表不含 576；reshape 按 dtype 与 x/head_size 对齐选 opt 或标量；rotary 按 is_neox 与 dtype 分派。
- id: lmdeploy-resource-timing
  kind: code
  section: 硬件约束方程与执行时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - attn-kernels
  - cache-kernels
  - pos-enc
  - cuda-compat
  - reduction-utils
  note: 给出 v1/v2 shared_mem 方程与各 head 的 outputs_size、64KiB 下 padded_max_seq_len≤16,384、普通/32N 线程与寄存器数组字节、32N head576 约 2.5KB/thread、reshape 16B 拷贝与 rotary 标量工作量。
- id: lmdeploy-trick-tradeoffs
  kind: code
  section: Trick 五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - attn-kernels
  - cache-kernels
  - pos-enc
  - cuda-compat
  - reduction-utils
  - pybind
  note: 逐项列出 32N 64-lane 归约、x=32/sizeof(cache_t) 分组、V block-major、float4 优化、auto-only、rotary 行 stride、32N 寄存器与 head576 覆盖、普通路径 VEC_SIZE 截断、非 auto 静默、blocksparse 忽略等代价与失效条件。
- id: lmdeploy-open-boundary
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - pybind
  - cache-h
  - lm-ops-h
  - attn-kernels
  - cache-kernels
  - pos-enc
  - cmake-lmdeploy
  - setup-module
  note: 未编译、未上机；列出普通/32N 覆盖缺口、blocksparse 未生效、非 auto 静默、32/64-lane 混用、KV 布局 x 依赖、rotary cos/sin stride、未绑定接口与测试覆盖等未决项。
---

## 核心结论

- **模块与构建**：`mcoplib.lmdeploy` 由 CMake 目标 `lmdeploy` 构建（`DESTINATION mcoplib`、`PREFIX ""`、`SUFFIX ${EXT_SUFFIX}`），源文件仅 `pybind.cpp`、`cache_kernels.cu`、`attention/attention_kernels.cu`、`pos_encoding_kernels.cu`；include dirs 为 `LMDEPLOY_SRCS_DIR`、`VLLM_SRC_DIR/attention`、`VLLM_SRC_DIR`（复用 `attention_dtypes.h`/`attention_utils.cuh`）；CUDA 选项 `--offload-arch=xcore1000 xcore1008 xcore1500 xcore1600` 且关闭 `maca-min-blocks-per-multiprocessor` 等告警；`BUILD_LMDEPLOY_SUBMODULE` 默认 ON，`setup.py` 在对应环境变量 ON 时加入 `CMakeExtension(name="mcoplib.lmdeploy")`（`mcoplib/CMakeLists.txt:402-439`、`mcoplib/setup.py:828-832`）。
- **公开入口只有 3 个**：`pybind.cpp` 只注册 `paged_attention_v1`（19 个参数，含 `k_scale/v_scale` 为 float 与 `kv_cache_dtype` 字符串）、`lmdeploy_rotary_embedding`、`reshape_and_cache_new`。`paged_attention_v2`（完整 launcher + reduce kernel，head 列表不含 576）、`batched_rotary_embedding`（有 kernel 与 host）、`swap_blocks`/`copy_blocks`（有实现）、`fused_add_rms_norm`（仅 `lm_ops.h` 声明）、`reshape_and_cache`/`reshape_and_cache_flash`/`convert_fp8`（仅 `cache.h` 声明）均未绑定或未定义；`page_reshape_kv_cache` 因 `sizeof(key_cache.dtype())==4` 恒真且调用宏被注释而成为空操作，`reshape_kv_cache` 未被实例化（`mcoplib/op/lmdeploy/ops/pybind.cpp:16-45`、`mcoplib/op/lmdeploy/ops/lm_ops.h:8-27`、`mcoplib/op/lmdeploy/ops/cache.h:9-26`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1336-1359`）。
- **Attention 双路径**：普通 `paged_attention_kernel` 用 `WARP_SIZE=32`、128 线程（4×32-lane）、`THREAD_GROUP_SIZE=max(32/BLOCK_SIZE,1)`、`VEC_SIZE=16/sizeof(scalar_t)`、`x=32/sizeof(cache_t)`；MACA 专用 `paged_attention_kernel_32N` 用 `MXWARP_SIZE=64`、128 线程（2×64-lane）、`TGS=max(64/BLOCK_SIZE,1)=8/4/2`、`mxblock_sum` 64-lane 归约。v1 分派：head_size 64/128/256/576→32N，80/96/112/120/192→普通；block_size 仅 8/16/32；其它 head/block 抛 `TORCH_CHECK`。v2 定义但不绑定（64/80/96/112/120/128/192/256，64/128/256→32N，`PARTITION_SIZE=512`，reduce kernel 用 32-lane `block_sum`）（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:30-34`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:195-220`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:644-698`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1416-1450`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1620-1651`）。
- **KV cache 契约**：`reshape_and_cache_new` 只接受 `kv_cache_dtype=="auto"`（其它 `TORCH_CHECK(false)`）；`is_mla = key.size(-1) != value.size(-1)` 时跳过 V 写入。fp32 恒走标量 `_layout`；fp16/bf16 在 `(x&7)==0 && (head_size&7)==0` 时走 `_layout_opt`（每线程 8 元素=16 B `float4` 读写），否则标量；`x=key_cache.size(4)`、`block_size=key_cache.size(3)`，写入 K 布局 `[nb, H, D/x, block, x]`、V 布局 `[nb, H, block, D]`；`k_scale/v_scale` 未使用；grid=num_tokens、block=min(num_heads*head_size,512)（`mcoplib/op/lmdeploy/ops/cache_kernels.cu:253-300`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:339-390`）。
- **Rotary 语义**：标量逐 `(token, head, rot_offset)` 计算；NeoX 取 `x=rot, y=embed_dim+rot`，GPT-J 取 `x=2*rot, y=2*rot+1` 且 cos 索引为 `x/2`；独立 `cos`/`sin` 张量按行 stride `2*embed_dim` 寻址但只读每行前 `embed_dim` 项；grid=num_tokens、block=min(num_heads*embed_dim,512)；`VLLM_DISPATCH_FLOATING_TYPES` 支持 fp32/fp16/bf16；positions 为 int64，`VLLM_LDG` 为 `__ldg`；无 dtype/边界检查。`batched_rotary_embedding` 用合并 `cos_sin_cache[(offset+pos)*rot_dim]` 但未绑定（`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:11-35`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:157-193`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:199-237`）。
- **静态正确性边界（需上机复核）**：①普通路径 `VEC_SIZE=16/sizeof(scalar_t)` 未除以 TGS，导致每个 thread group 的 K 覆盖为 `TGS*floor((H/TGS)/VEC)*VEC`：bf16/half 下 block_size=8 时 H=80/112/120 只覆盖 64/96/96 维，block_size=16 时 H=120 只覆盖 112 维（fp32 block8 H=120 覆盖 112）；②32N 的 head=576 V 循环中 `NUM_V_VECS_PER_THREAD=72>64`、`NUM_COLS_PER_ITER=1`，`laneid=lane%72` 仅 0..63，只累加每 token 前 512/576 维；③blocksparse 未生效（普通 kernel 只算不用 `bs_block_offset`，32N 中该段在 `#if 0` 内）；④attention 内本地 `DISPATCH_BY_KV_CACHE_DTYPE` 只有 `"auto"` 分支且无 else，非 auto dtype 静默不启动；⑤32N launcher 的 `outputs_size` 按 32-lane 的 `NUM_WARPS=4` 计算而 kernel 只用 2 个 64-lane warps，SMEM 过分配约 2×（安全但浪费）（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:214-220`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:858-860`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1490-1501`）。

## Shape-Regime 与分派切换表

| Shape/Regime 或配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| 构建：mcoplib.lmdeploy | 编译目标与头文件耦合 | 4 个 TU；include dirs 含 vLLM attention/vllm；`--offload-arch=xcore1000/1008/1500/1600` | CMake target lmdeploy → mcoplib；setup 在 env ON 时加入扩展 | `mcoplib/CMakeLists.txt:402-439`、`mcoplib/setup.py:828-832` |
| 绑定面：公开 op | 接口兼容 | 仅 3 个：paged_attention_v1、lmdeploy_rotary_embedding、reshape_and_cache_new | 其余 v2/batched_rotary/copy/swap 等未绑定或未定义 | `mcoplib/op/lmdeploy/ops/pybind.cpp:16-45` |
| v1 head_size 分派 | 32N 64-lane vs 普通 32-lane | 64/128/256/576→32N；80/96/112/120/192→普通；block_size 仅 8/16/32 | 每 head 一个 CTA（grid=(heads,seqs,1)）；block=128 | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1416-1450`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1473-1487` |
| v2（未绑定） | 分区并行 + reduce | head 64/80/96/112/120/128/192/256；64/128/256→32N；PARTITION_SIZE=512 | grid=(heads,seqs,ceil(max_seq_len/512))；reduce grid=(heads,seqs) | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1620-1651`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1109-1211` |
| 普通 `paged_attention_kernel` | 32-lane 归约与 K 尾部向量 | 128 thr；TGS=32/BS（4/2/1）；VEC_SIZE=16/sizeof(scalar_t)；x=32/sizeof(cache_t)；64KiB SMEM | 每 warp 处理 block stride；K 预取 1 步；V 以 16B 向量累加，fp32 acc | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:195-220`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:414-541` |
| 32N `paged_attention_kernel_32N` | 64-lane 归约与寄存器数组 | 128 thr=2×64-lane；TGS=64/BS（8/4/2）；VEC_SIZE=16/sizeof(scalar_t)；x=32/sizeof(cache_t) | 每 warp 处理 block stride；K/V 双缓冲预取；`mxblock_sum` 64-lane 归约 | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:644-698`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:858-968` |
| KV cache dtype | 量化支持缺失 | `"auto"` 时 fp32/fp16/bf16；attention 非 auto 静默不启动；reshape 非 auto 抛错 | attention 仅 kAuto 模板实例；reshape 仅 auto 分支 | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1490-1501`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:367-388` |
| reshape_and_cache_new（fp32） | 标量逐元素，无向量化 | grid=num_tokens；block=min(H*heads,512)；n=H*heads 元素/线程循环 | `_layout` 标量写 K 与（非 MLA）V | `mcoplib/op/lmdeploy/ops/cache_kernels.cu:367-369`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:201-251` |
| reshape_and_cache_new（fp16/bf16 对齐） | 16B float4 拷贝 | 条件 `(x&7)==0 && (head_size&7)==0`；n=H*heads/8 threads/token | `_layout_opt` 每线程 16B 读 K/V、16B 写 cache；MLA 跳过 V | `mcoplib/op/lmdeploy/ops/cache_kernels.cu:370-384`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:253-300` |
| reshape_and_cache_new（未对齐/MLA） | 标量路径；MLA 只写 K | 非对齐回退 `_layout`；`is_mla = key.size(-1)!=value.size(-1)` | 同 `_layout`；MLA 不写 V | `mcoplib/op/lmdeploy/ops/cache_kernels.cu:352-384`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:244-249` |
| lmdeploy_rotary_embedding | 标量旋转，无向量化 | grid=num_tokens；block=min(num_heads*embed_dim,512)；NeoX/GPT-J 两模板 | 每 block 一 token，循环 Q 再 K，每线程处理一个 (head,rot_offset) 对 | `mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:102-125`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:157-193` |
| batched_rotary_embedding（未绑定） | 合并 cos_sin_cache 与 offset | grid=num_tokens；block=min(num_heads*rot_dim/2,512)；`cos_sin_cache[(offset+pos)*rot_dim]` | 与 rotary 同 kernel 逻辑但带每 token offset | `mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:127-153`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:199-237` |
| copy_blocks / swap_blocks（未绑定） | 逐元素拷贝 / 主机循环 memcpy | grid=(layers,pairs)、block=min(1024,numel_per_block)；swap 逐 block `cudaMemcpyAsync` | copy_blocks 每线程复制 K/V 元素；swap 需要 CPU block_mapping | `mcoplib/op/lmdeploy/ops/cache_kernels.cu:22-61`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:67-146` |
| blocksparse 参数 | 稀疏 mask 未实现 | `blocksparse_vert_stride>1` 选 `IS_BLOCK_SPARSE=true` 实例 | 普通 kernel 计算 `bs_block_offset` 但未使用；32N 该段 `#if 0` | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:264-277`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:706-724` |

## 硬件约束方程与执行时序

按 [c500 硬件卡](../../../metax/hardware/guides/c500.md) 口径：每 AP 2048 threads（4 PEU×8 waves×64）、64 KiB shared、每 wave 上限 256 MTREG/104 STREG；保守使用 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（`c500.md:178`，`streg=104` 得 7 waves/PEU，低于硬件 8 waves，需编译器占用率报告确认）。本扩展同时存在两套 lane 口径：`cuda_compat.h` 非 USE_ROCM 分支定义 `WARP_SIZE=32`（`VLLM_SHFL_*` 用 `uint32_t(-1)` mask），而 `MXWARP_SIZE=64` 且 `MXVLLM_SHFL_*` 用 `uint64_t(-1)` mask；128 线程 block=2 个 64-thread wave（或 4 个 32-lane pseudo-warp），512 线程=8 waves，1024 线程=16 waves。相关算子卡见 [QKV/Norm/RoPE 融合卡](../../../kernel/shared/optimizations/mcoplib-fused-qkv-norm-rope-quant-kv-insert-kernels.md) 与 [TopK/HiSparse/NVFP4 卡](../../../kernel/shared/operators/mcoplib-topk-histogram-hisparse-and-nvfp4-mla-cache.md)。

**字节/线程方程（可复算）**

- **attention v1 shared memory**：`NUM_WARPS=NUM_THREADS/WARP_SIZE=4`；`padded_max_seq_len=ceil(max_seq_len/BLOCK_SIZE)*BLOCK_SIZE`；`logits_size=padded_max_seq_len*4`；`V_VEC_SIZE=16/sizeof(CACHE_T)`；`NUM_V_VECS_PER_THREAD=head_size/V_VEC_SIZE`；`NUM_COLS_PER_ITER=max(WARP_SIZE/NUM_V_VECS_PER_THREAD,1)`；`outputs_size=4*head_size*4*NUM_COLS_PER_ITER`；`shared_mem_size=max(logits_size, outputs_size)`。bf16 下：H=64 → V_VECS 8、COLS 4、outputs 4,096 B；H=80 → 10、3、3,840 B；H=120 → 15、2、3,840 B；H=128 → 16、2、4,096 B；H=256 → 32、1、4,096 B；H=576 → 72、1、9,216 B。64 KiB AP 上限给出 `padded_max_seq_len ≤ 16,384`（即 `max_seq_len` 受 block_size 上取整约束），v1 的 logits 与输出共用 `shared_mem`（`__syncthreads` 后 `out_smem` 覆盖 logits 区）；v2 主 kernel `logits_size=512*4=2,048 B`、`outputs_size` 同式、reduce smem=`2*max_num_partitions*4 B`（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1399-1410`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1601-1615`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:515-540`）。
- **普通 kernel 寄存器/共享**：静态 shared `q_vecs[TGS][NUM_VECS]` = `TGS*NUM_VECS*16 B`（bf16）；每线程 K 双份 `load_k+compute_k` = `2*NUM_VECS*16 B`；V 双份 `v_vecs+v_prev_vecs` = `2*NUM_LGT*16 B`（`NUM_LGT=ceil(BLOCK_SIZE/NUM_COLS_PER_ITER)` 标量拷贝后 V 宏又除以 NUM_COLS，见源码）加 `accs[V_VEC_SIZE]` 与 `reg_log/reg_prev_log[NUM_LGT]`；输出 `out_smem=4*NUM_COLS*HEAD_SIZE*4 B`。例：bf16 H=80、block=16 → TGS=2、`NUM_VECS=floor(40/8)=5`、K=160 B/thread；V_VECS=10、COLS=3、LGT=ceil(16/3)=6 → V 数组 192 B+32 B；out_smem=4*3*80*4=3,840 B。同一例中每 group K 覆盖 `TGS*NUM_VECS*8=80` 维（恰好），但 block_size=8（TGS=4）时 NUM_VECS=floor(20/8)=2 → 覆盖 `4*2*8=64` 维，缺失 16 维（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:214-220`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:414-429`）。
- **32N kernel 寄存器/共享**：128 线程=2 个 64-lane warp；`TGS=64/BLOCK_SIZE`（8/4/2）；`NUM_VECS=floor((HEAD_SIZE/TGS)/VEC_SIZE)`；K 双份 `2*NUM_VECS*16 B`；V `NUM_V_VECS_PER_THREAD=HEAD_SIZE/8`、`COLS=max(64/NUM_V_VECS,1)`、`NUM_LGT=BLOCK_SIZE/COLS`（整除，非 ceil），V 双份 `2*NUM_LGT*16 B`+`accs*4 B`；`out_smem` 实际使用 `2*COLS*HEAD_SIZE*4 B`，launcher 却按 4 个 32-lane warps 分配 `outputs_size=4*head*4*COLS`（约 2×）。例 bf16 H=256、block=32 → TGS=2、NUM_VECS=16、K=512 B/thread；V_VECS=32、COLS=2、LGT=16 → V=512 B+128 B；launcher outputs=4*256*4*2=8,192 B，kernel 用 2*2*256*4=4,096 B。例 H=576、block=32 → TGS=2、NUM_VECS=floor(288/8)=36 → K=1,152 B/thread；V_VECS=72、COLS=1、LGT=32 → V=1,024 B+288 B；仅寄存器数组约 2.5 KB/thread（≈600+ 个 32-bit 寄存器），远超每线程常规预算，spill/occupancy 风险极高；且 `laneid=lane%72` 仅 0..63、`physical_block_offset=lane/72=0`，每个 token 只覆盖 64 个 V 向量块=512 维，尾部 64 维（512..575）不被 `accs` 累加（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:644-698`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:858-968`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1400-1410`）。
- **softmax 数值**：两路径 logits 用 fp32 shared；`qk = scale * Σ dot(Q,K)`，bf16/half 的 `atten_dot` 把两元素转 float 后乘；`__expf(logits-qk_max)`；`exp_sum` 用 `block_sum`（32-lane）或 `mxblock_sum`（64-lane）；`inv_sum=__fdividef(1, exp_sum+1e-6f)`；V 累加用 `atten_mul`，其中 bf16/half 权重先 `__float2bfloat16`/`__float2half` 舍入回 scalar_t 再转 float 与 V 相乘（即 V 权重精度被降到输入 dtype）；最终 `from_float` 写回（`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:112-138`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:388-401`、`mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:840-845`）。
- **reshape_and_cache_new**：`grid=num_tokens`、`block=min(num_heads*head_size,512)`；标量路径每 token `n=num_heads*head_size` 元素，线程循环 `i=tid; i<n; i+=blockDim`，每元素一次 K 读+一次 cache 写，非 MLA 再 V 读+写；opt 路径 `n=num_heads*head_size/8`，每线程 `i=t*8` 做 16 B `float4` K 读+16 B 写、非 MLA 再 16 B V 读+写；`head_size%8==0 && x%8==0` 保证 `float4` 对齐且不跨 x 分组（`x_offset=(i%H)%x` 为 8 的倍数）（`mcoplib/op/lmdeploy/ops/cache_kernels.cu:253-300`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:339-390`）。
- **rotary**：`grid=num_tokens`、`block=min(num_heads*embed_dim,512)`（最多 8 waves）；每 token 处理 `nq=num_heads*embed_dim` 个 Q 对与 `nk=num_kv_heads*embed_dim` 个 K 对，线程按 blockDim 循环；每对读 `arr[x],arr[y]` 两次、读 cos/sin 各一次（`VLLM_LDG`=`__ldg`）、写回两次；cos/sin 行偏移 `pos*2*embed_dim`，但只使用前 `embed_dim` 项；`positions` 为 int64。batched 版本 block=min(num_heads*rot_dim/2,512)，cache 行偏移 `(cos_sin_cache_offset+pos)*rot_dim`（`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:11-35`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:157-193`、`mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:199-237`）。
- **copy_blocks / swap_blocks**：copy_blocks `grid=(num_layers,num_pairs)`、`block=min(1024,numel_per_block)`，每线程复制 K 与 V 各一层元素（`VLLM_DISPATCH_FLOATING_AND_BYTE_TYPES`：fp32/fp16/bf16/uint8）；swap_blocks 用 CPU `block_mapping` 循环 `cudaMemcpyAsync` 每对 block 一次，`block_mapping[i]` 的 `.item()` 读取会引入 CPU-GPU 同步（`mcoplib/op/lmdeploy/ops/cache_kernels.cu:22-61`、`mcoplib/op/lmdeploy/ops/cache_kernels.cu:99-146`）。

**执行流（构建到三个绑定入口与分派）**

```
CMake target lmdeploy (4 srcs; offload-arch xcore1000/1008/1500/1600)
  -> mcoplib.lmdeploy module (pybind.cpp: 3 defs)
     |- paged_attention_v1(out, query, key_cache, value_cache, ...)
     |    kv_cache_dtype must equal "auto" (otherwise local macro no-op!)
     |    block_size in {8,16,32}; head_size:
     |      64/128/256/576 -> paged_attention_v1_32N_kernel (MXWARP_SIZE=64)
     |      80/96/112/120/192 -> paged_attention_v1_kernel (WARP_SIZE=32)
     |    grid=(num_heads, num_seqs, 1), block=128, smem=max(logits,outputs)
     |    K read layout [nb, kvh, D/x, bs, x], x=32/sizeof(cache_t)
     |    V read layout [nb, kvh, bs, D] (token-major within block)
     |- reshape_and_cache_new(key, value, key_cache, value_cache, slot_mapping,
     |                        kv_cache_dtype="auto", kv_scale, v_scale)
     |    fp32 -> _layout; fp16/bf16 -> _layout_opt if x%8==0 && D%8==0
     |    writes K [nb, H, D/x, bs, x], V [nb, H, bs, D] (skip V if MLA)
     |    grid=num_tokens, block=min(num_heads*head_size, 512)
     |- lmdeploy_rotary_embedding(positions, query, key, head_size, cos, sin,
     |                            is_neox)
          grid=num_tokens, block=min(num_heads*embed_dim, 512)
          NeoX: x=rot, y=embed_dim+rot; GPT-J: x=2rot, y=2rot+1, cos[x/2]
          cos/sin row stride = 2*embed_dim (only first embed_dim read)
```

**Attention 单轮 block 迭代时序（普通/32N 共用结构）**

```
prologue: load Q -> q_vecs[TGS][NUM_VECS] (shared); __syncthreads()
K loop (block_idx starts start_block + warp_idx, stride NUM_WARPS):
  load next block table[block_idx+2*NUM_WARPS] into kv_offset1
  copy load_k -> compute_k; prefetch next block into load_k
  for each thread group: physical_token = (tg + i*WARP) % BLOCK_SIZE
     qk = scale * sum_j sum_k atten_dot(q_vecs, compute_k) [xor reduce TGS]
     alibi: qk += slope * (token_idx - seq_len + 1)
     if offset==0: logits[token] = (token>=seq_len ? 0 : qk); update qk_max
softmax: warp/block max -> __expf -> exp_sum (block_sum 32 / mxblock_sum 64)
         -> logits *= __fdividef(1, exp_sum + 1e-6)
V loop: prefetch next block V; accs[j] += atten_mul(v_vec, logits[token], j)
        out_smem[warp*COLS*H + physical_block*H + laneid*VEC] = accs
        final: out[i] = from_float(sum_j out_smem[j*H+i])
```

## Trick 五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 普通(32-lane) + 32N(64-lane) 双 kernel | 普通路径贴近 vLLM 源码复用；32N 使用 MACA 64-lane 硬件归约 | 代码/实例翻倍；32N 仅覆盖部分 head；v2 reduce 仍 32-lane | softmax 数学相同；32N 的 `mxblock_sum` 按 64-lane 归约；普通 `block_sum` 按 32-lane | MACA 64-lane 上普通路径的 `uint32_t(-1)` mask 语义未验证；32N head576 V 尾缺失 | kernel |
| K cache `x=32/sizeof(cache_t)` 分组 | 每组 32 B 连续，16B 向量读取 | x 随 cache dtype 变化（bf16/half=16、fp32=8）；必须与 reshape 写入的 `key_cache.size(4)` 一致 | 纯布局；不改数值；但 stride 错会读错 token/head | 若传入 legacy x=8 的 K cache 且无重排（`page_reshape_kv_cache` 空操作）则数据错位 | kernel+host |
| V cache block-major `[nb,H,block,D]` | 每 token 的 V 向量连续，16B 合并 | 与经典 `[nb,H,D,block]` 布局不同；reshape 与 attention 必须一致 | 纯布局；MLA 时 `is_mla` 跳过 V 写，attention 若再读 V 则读旧值 | 用旧布局或 MLA 仍读 V 会结果错误 | kernel+host |
| `_layout_opt` float4 8 元素 | 每线程 16B 读写替代 8 次标量，提升拷贝带宽 | 要求 `x%8==0 && head_size%8==0`；fp32 不接受 opt 分支 | 纯位拷贝，无量化/舍入；结果与标量路径逐位一致 | 未对齐 head 退化标量；fp32 恒标量（可优化但无害） | kernel |
| `reshape_and_cache_new` auto-only | 免去 FP8/INT8 量化路径编译 | 非 auto 直接 `TORCH_CHECK`；`k_scale/v_scale` 未使用 | 无缩放、无量化，直接复制；MLA 仅写 K | 传 fp8/int8 会抛错；期望量化的调用不适用 | host+kernel |
| rotary 独立 cos/sin + `2*embed_dim` 行 stride | 直接复用 vLLM 风格 `[max_pos,2*embed_dim]` 缓存 | 每行只用前 `embed_dim` 项，后一半浪费；必须按 2*embed_dim 步长分配 | `x'=x cos - y sin; y'=y cos + x sin`；NeoX 配对 `(rot, rot+embed)`；GPT-J 配对 `(2rot,2rot+1)` 且 cos 索引 `rot`；标量表达式在 scalar_t 上完成，无显式 fp32 中间量 | 调用方按 `[pos,embed_dim]` 分行会读错行；精度取决于编译器对 bf16/half 的提升 | kernel |
| 每 token 一个 block（rotary） | 实现简单、无需跨 token 同步 | grid=num_tokens；block 最大 512；小 head/token 数时线程利用率低 | 逐对旋转，确定性；positions int64 直接寻址 | decode token 少时启动/占用低；num_heads*embed_dim<512 有闲置线程；无向量化 | kernel |
| 32N K/V 寄存器数组与预取 | 将 K/V 留在寄存器，隐藏加载延迟 | head576/block32 仅 K/V 数组≈2.5 KB/thread（600+ 寄存器量级），spill/occupancy 严重；launcher outputs_size 2× 过分配 | 数值同 softmax；但 V 覆盖缺 64 维（head576）会系统性低估 | 32N head576 很可能 spill 或结果偏差；需实测/单测对照 | kernel+launcher |
| 普通路径 `VEC_SIZE=16/sizeof(scalar_t)` 未除 TGS | 向量宽度简单、与 D 无关 | 每 group QK 覆盖 `TGS*8*floor(H/(TGS*8))`；bf16 block8 下 H80/112/120 缺 16/16/24 维，block16 H120 缺 8 维；fp32 block8 H120 缺 8 维 | 尾部 QK 项未累加 → 分数与输出错误（V 路径仍读全维，前后不一致） | 典型 head=80/120 配 block8 直接错；应使用 block16/32 或 32N；需单测确认 | kernel |
| 本地 `DISPATCH_BY_KV_CACHE_DTYPE` 仅 auto 且无 else | 避免 FP8 编译复杂度 | 非 auto dtype 不报错、不启动，直接返回 | 无量化；输出保持旧值或未初始化 | 用户传 `"fp8"` 等得到静默错误而非异常（源码级风险） | host |
| blocksparse 参数 / `IS_BLOCK_SPARSE` | 保持 API 兼容 | 普通 kernel 只计算 `bs_block_offset/q_bs_block_id` 不使用；32N 对应段置于 `#if 0` | 实际按 dense 计算，没有稀疏跳过；与稀疏预期不一致 | 传 `blocksparse_vert_stride>1` 无剪枝效果且可能与参考结果不符 | kernel |
| 未绑定/死代码（v2、batched_rotary、copy/swap、page_reshape） | 复用 vLLM/lmdeploy 代码 | 不在 pybind 接口内；v2 head 列表不含 576；`page_reshape_kv_cache` 判 `sizeof(dtype)==4` 恒真且调用被注释 | 不影响已绑定 3 个 op；但若期望调用 v2/重排会 ImportError/无操作 | 依赖未绑定接口的调用方无法使用；复用旧缓存布局无重排路径 | host+kernel |

## 源码证据（固定 HEAD）

固定 HEAD：`39511c53f37e309128284b5fd0097cbe3ee721de`（下表各文件同一 SHA）。

| 文件 | 关键行范围 | 证据要点 |
|---|---|---|
| `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu` | `mcoplib/op/lmdeploy/ops/attention/attention_kernels.cu:1-1722` | 普通/32N paged attention、v2 reduce、K/V 布局转换（死代码）、v1/v2 launcher 与 head/block 分派、本地 dtype 宏 |
| `mcoplib/op/lmdeploy/ops/cache_kernels.cu` | `mcoplib/op/lmdeploy/ops/cache_kernels.cu:1-390` | swap/copy_blocks、reshape 标量/layout/opt kernel、reshape_and_cache_new auto-only 分派 |
| `mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu` | `mcoplib/op/lmdeploy/ops/pos_encoding_kernels.cu:1-237` | NeoX/GPT-J 标量旋转、lmdeploy/batched rotary host、dtype 分派 |
| `mcoplib/op/lmdeploy/ops/pybind.cpp` | `mcoplib/op/lmdeploy/ops/pybind.cpp:1-49` | 仅 3 个 m.def 绑定 |
| `mcoplib/op/lmdeploy/ops/cache.h` | `mcoplib/op/lmdeploy/ops/cache.h:1-26` | swap/copy/reshape 系列声明（部分未定义） |
| `mcoplib/op/lmdeploy/ops/lm_ops.h` | `mcoplib/op/lmdeploy/ops/lm_ops.h:1-28` | paged_attention_v1/v2、fused_add_rms_norm、rotary 声明 |
| `mcoplib/op/lmdeploy/ops/cuda_compat.h` | `mcoplib/op/lmdeploy/ops/cuda_compat.h:1-57` | WARP_SIZE=32、MXWARP_SIZE=64、VLLM/MXVLLM shuffle 宏、VLLM_LDG |
| `mcoplib/op/lmdeploy/ops/dispatch_utils.h` | `mcoplib/op/lmdeploy/ops/dispatch_utils.h:1-31` | VLLM_DISPATCH_FLOATING_TYPES / FLOATING_AND_BYTE_TYPES |
| `mcoplib/op/lmdeploy/ops/reduction_utils.cuh` | `mcoplib/op/lmdeploy/ops/reduction_utils.cuh:1-95` | warpReduce/blockReduce 按 WARP_SIZE=32 模板 |
| `mcoplib/CMakeLists.txt` | `mcoplib/CMakeLists.txt:139-144`；`mcoplib/CMakeLists.txt:402-439` | BUILD_LMDEPLOY_SUBMODULE 默认 ON；lmdeploy target 源文件、include dirs、xcore 编译选项 |
| `mcoplib/setup.py` | `mcoplib/setup.py:100-101`；`mcoplib/setup.py:234-235`；`mcoplib/setup.py:828-832` | mcoplib.lmdeploy 扩展名处理与 env 开关加入 ext_modules |
| `mcoplib/unit_test/test_paged_attention_v1.py`、`mcoplib/unit_test/test_reshape_and_cache_new.py`、`mcoplib/unit_test/test_lmdeploy_rotary_embedding.py` | `mcoplib/unit_test/test_paged_attention_v1.py:1-263`；`mcoplib/unit_test/test_reshape_and_cache_new.py:1-266`；`mcoplib/unit_test/test_lmdeploy_rotary_embedding.py:1-235` | 三份导入 `mcoplib.lmdeploy` 的算子正确性/性能测试（本卡未运行） |

## 未决问题与验证边界

- **未编译、未上机**：本卡仅静态阅读固定快照；三个绑定 op 的正确性、性能与数值误差均未执行。`unit_test/test_paged_attention_v1.py`、`test_reshape_and_cache_new.py`、`test_lmdeploy_rotary_embedding.py` 存在（导入 `mcoplib.lmdeploy`），但未在 C500/C600U 上运行；`--offload-arch` 与板卡对应关系未验证。
- **普通路径 QK 覆盖缺口**：`VEC_SIZE=16/sizeof(scalar_t)` 未除以 `THREAD_GROUP_SIZE`，`NUM_VECS=floor((H/TGS)/VEC)`；静态推导 bf16/half 下 block8 配 H=80/112/120 仅覆盖 64/96/96 维、block16 配 H=120 仅 112 维，fp32 block8 配 H=120 仅 112 维；V 路径仍按 `NUM_V_VECS=H/V_VEC` 覆盖全维，造成 QK 与 V 不一致。需要用 head∈{80,112,120} × block∈{8,16,32} 做数值对拍确认；若测试未覆盖这些组合，属于潜在缺陷。
- **32N head=576 V 尾部与寄存器压力**：`NUM_V_VECS_PER_THREAD=72 > MXWARP_SIZE=64`，`NUM_COLS_PER_ITER=max(64/72,1)=1`，`physical_block_offset=lane/72=0`、`laneid=lane%72∈[0,63]`，每 token 只覆盖 64×8=512 维（缺 512..575）；同时 `NUM_LGT=BLOCK_SIZE/1` 使 block32 时 V 数组达到 32×16 B×2，加上 K 36×16 B×2，总量约 2.5 KB/thread。需上机确认是否 spill 以及 head=576 输出是否缺尾维。另外 32N launcher 的 `outputs_size` 使用 32-lane `NUM_WARPS=4`，比 kernel 的 64-lane `NUM_WARPS=2` 多分配 2×，属安全浪费。
- **blocksparse 未生效**：`IS_BLOCK_SPARSE=true` 实例被 launcher 选中，但普通 kernel 仅计算 `bs_block_offset`/`q_bs_block_id` 从未在 K/V 循环中使用；32N kernel 的对应代码整体位于 `#if 0`。因此 `blocksparse_vert_stride>1` 实际仍按 dense 计算（且 `blocksparse_*` 参数不改变结果）；需确认 lmdeploy 上游是否依赖稀疏 mask。
- **非 auto dtype 静默返回**：attention 文件内本地 `DISPATCH_BY_KV_CACHE_DTYPE` 只有 `if (KV_DTYPE == "auto")` 分支，无 else/`TORCH_CHECK`；`paged_attention_v1` 收到 `"fp8"` 等字符串时不会启动 kernel 也不会报错（输出可能保持未初始化）。`reshape_and_cache_new` 则对非 auto 抛 `TORCH_CHECK(false)`。在补齐前应保持 `"auto"` 并在上层校验。
- **32-lane 与 64-lane 混用**：普通 kernel 与 v2 reduce 使用 `WARP_SIZE=32` 和 `VLLM_SHFL_*`（`uint32_t(-1)` mask），32N 主 kernel 使用 `MXWARP_SIZE=64` 和 `MXVLLM_SHFL_*`（`uint64_t(-1)` mask）；v2 的 32N 主 kernel 后接 32-lane `paged_attention_v2_reduce_kernel`。C500 wave=64，普通路径的 `block_sum`/`qk_max` xor 归约与 mask 行为需上机验证；`cuda_compat.h` 与 vLLM 的 `attention_utils.cuh` 同时/重复定义 `WARP_SIZE`（编译选项已 `--Wno-macro-redefined`，存在 include 顺序依赖）。
- **KV 布局与重排死路径**：attention 期望 K `[nb,H,D/x,block,x]` 且 `x=32/sizeof(cache_t)`（bf16/half=16、fp32=8）、V `[nb,H,block,D]`；`reshape_and_cache_new` 写入用 `x=key_cache.size(4)`，因此兼容性要求调用方传入 `key_cache.size(4)==32/sizeof(cache_t)` 且维度为 5D/4D。`page_reshape_kv_cache` 因 `sizeof(key_cache.dtype())==4` 恒真且 `CALL_RESHAPE_BLOCK_SIZE` 被注释而无操作；`reshape_kv_cache` 未实例化；`reshape_and_cache_kernel` 旧 kernel 未被调用。若 lmdeploy 运行时使用 legacy x=8 布局，本扩展没有可用重排入口。
- **rotary 契约**：`lmdeploy_rotary_embedding` 中 cos/sin 按 `pos*2*embed_dim` 寻址但只读前 `embed_dim` 项，调用方必须按 `[max_pos, 2*embed_dim]` 分配（即使后一半不用）；`embed_dim=cos.size(-1)/2`，`num_heads=query.size(-1)/head_size`，未检查 cos/sin 最大行数、head_size 整除、positions 越界与 dtype 一致性；标量表达式在 scalar_t 上完成，bf16/half 精度路径未与 fp32 中间量对照；`batched_rotary_embedding` 的合并 cache `[pos, rot_dim]` 布局与独立 cos/sin 不同且未绑定。
- **测试与接口覆盖**：`unit_test/test_reshape_and_cache_new.py:140-144` 示例显示 legacy `key_cache` 可传 x=8，与 32N bf16 需要的 x=16 不同；`test_paged_attention_v1.py:172-177` 用 `block_size=16`、32 q heads、8 kv heads。需核对实际 `key_cache.shape[4]`/head_size 组合与未绑定接口依赖。
