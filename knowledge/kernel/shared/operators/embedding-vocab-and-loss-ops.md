---
type: Operator
title: vocab_parallel_embedding、Embedding 反向与 CrossEntropy/NLL/在线 LSE 算子契约
description: 覆盖 mcoplib/SGLang 的 vocab-parallel embedding 融合查找、mcPytorch Embedding/EmbeddingBag 反向的确定性 scatter 与 FP32 累加、CrossEntropy 与 NLLLoss 的 log_softmax+weighted 组合契约、softmax/在线 log-sum-exp 稳定合并，以及 DCP LSE reduce 与 fused_router_drop 的损失融合边界。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-vocab-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/vocab_parallel_embedding_kernels.cu#L1-L172
  locator: op/vllm/vocab_parallel_embedding_kernels.cu
  role: implementation
- key: src-vllm-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/torch_bindings.cpp#L765-L805
  locator: csrc/libtorch_stable/torch_bindings.cpp
  role: header
- key: src-vllm-ops-h
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/ops.h#L800-L820
  locator: csrc/libtorch_stable/ops.h
  role: header
- key: src-vocab-test
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_vocab_parallel_embedding.py#L20-L180
  locator: unit_test/test_vocab_parallel_embedding.py
  role: evidence
- key: src-sglang-vocab-ops
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py#L1-L100
  locator: python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py
  role: implementation
- key: src-sglang-vocab-layer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/vocab_parallel_embedding.py#L55-L305
  locator: python/sglang/srt/layers/vocab_parallel_embedding.py
  role: implementation
- key: src-embedding-cu
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Embedding.cu#L30-L383
  locator: aten/src/ATen/native/cuda/Embedding.cu
  role: implementation
- key: src-embedding-bwd
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu#L20-L345
  locator: aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu
  role: implementation
- key: src-embedding-bag
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/EmbeddingBag.cu#L200-L410
  locator: aten/src/ATen/native/cuda/EmbeddingBag.cu
  role: implementation
- key: src-loss-nll
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/LossNLL.cpp#L30-L665
  locator: aten/src/ATen/native/LossNLL.cpp
  role: implementation
- key: src-loss-cu
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Loss.cu#L145-L595
  locator: aten/src/ATen/native/cuda/Loss.cu
  role: implementation
- key: src-softmax-cu
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/SoftMax.cu#L50-L1985
  locator: aten/src/ATen/native/cuda/SoftMax.cu
  role: implementation
- key: src-persistent-softmax
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh#L1-L360
  locator: aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  role: implementation
- key: src-online-attn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L275-L455
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: src-dcp-lse
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu#L135-L220
  locator: op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu
  role: implementation
- key: src-fused-router
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/fused_router_drop.py#L70-L165
  locator: mcoplib/fused_router_drop.py
  role: implementation
aliases:
- vocab parallel embedding maca
- fused cross entropy logsoftmax nll
- embedding backward scatter add
- online lse loss reduction
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: contract-vocab-parallel-embedding
  operator: vocab_parallel_embedding
  match:
    out: '[num_tokens, hidden]，与 weight dtype 相同且连续'
    input_ids: 'int32 或 int64，连续'
    weight: '[num_rows, hidden]，2D 且 stride(1)==1'
    vocab_windows: 'org_vocab_start_index/end、num_org_vocab_padding、added_vocab_start_index/end'
  pending: []
  boundary: '本 rank 不拥有的 token 写零行，使后续 all-reduce 精确；SGLang Triton 版本用 constexpr 折叠区间比较，mcoplib 版本按 out/weight 地址 OR row_bytes 的 2/4/8/16 对齐派发 uint8/16/32/2x32/4x32 向量类型；空 token 直接返回。'
  semantics: '一次融合完成词表区间掩码、id 平移（base 用 id-org_start，added/LoRA 用 id+added_row_offset）、gather 与未命中零填充；输入 token 不在两个区间时整行写零。'
  fields:
    added_row_offset: 'org_vocab_end_index - org_vocab_start_index + num_org_vocab_padding - added_vocab_start_index（mcoplib 侧）'
    SGLang_added_offset: 'added_vocab_start_index - (org_vocab_end_index - org_vocab_start_index) - num_org_vocab_padding，local_id = token - added_offset'
  variants:
  - v-vocab-embed-mcoplib
  - v-vocab-embed-sglang-triton
  - v-vocab-embed-vllm-binding
  evidence:
  - src-vocab-kernel
  - src-sglang-vocab-ops
  - src-sglang-vocab-layer
  - src-vllm-bindings
- id: contract-embedding-backward
  operator: embedding_backward
  match:
    grad: '二维 [num_indices, embedding_dim] 或等价视图'
    indices: 'int32/int64；lengths 与 grad 第一维匹配'
    padding_idx: '命中该行长度的项跳过，不写梯度'
    scale_grad_by_freq: '为真时按出现次数缩放，每行梯度为 grad / count'
  pending: []
  boundary: 'MACA 特征核用 blockDim.y=16、1024 线程上限与 shared-memory 匹配组实现无 atomic 的确定性累加；通用路径用 CUB radix_sort + unique_by_key + partial segment，再在 FP32 partial_weight 上累加后一次写入 gradWeight；EmbeddingBag max 反向仍使用 atomicAdd 且显式 alertNotDeterministic。'
  semantics: '反向把多条索引对应的 grad 累加到同一权重行并可选除以频次；要求同一目标行的所有 warp 串行合并，最终一次加到 grad_weight 或由 sum_and_scatter 写回，避免对输出行重复写入。'
  fields:
    NROWS_PER_THREAD: '10（EmbeddingBackwardKernel.cu）'
    SZ: '4（embedding_backward_kernel 的每线程 grain）'
    fp32_partial: 'half/bfloat16 输入的梯度部分和用 float32 存储'
  variants:
  - v-embedding-backward-scatter
  - v-embedding-bag-segment
  evidence:
  - src-embedding-cu
  - src-embedding-bwd
  - src-embedding-bag
- id: contract-cross-entropy
  operator: cross_entropy
  match:
    self: '1D/2D 的 logits，class_dim 为 0（1D）或 1（2D）'
    target: '与 self 同形时为概率目标（floating）；否则为 0D/1D 类别索引（不允许 ignore_index 与概率目标同用）'
    weight: 'optional 1D，长度等于 n_classes'
    reduction: 'Mean | Sum | None'
  pending: []
  boundary: '固定 mcPytorch 快照没有单一 fused cross_entropy kernel：实现是 log_softmax + nll_loss（或概率目标/标签平滑的加权求和）组合；label_smoothing 要求 <=1.0；概率目标路径 ignore_index < 0，否则 TORCH_CHECK 失败；空输入 Mean 返回 NaN。'
  semantics: '默认路径 nll_loss_nd(log_softmax(self))；概率目标路径 -sum(target * log_softmax(self) * weight) 并按 Mean 归一化；label smoothing 为 (1-ls)*nll + ls/n_classes*smooth_loss，smooth_loss 对 ignore_index 置零并按权重或有效样本数归一化。'
  fields:
    log_softmax: 'at::log_softmax(self, class_dim, self.scalar_type())'
    mean_prob_target: 'input.sym_numel() / n_classes'
  variants:
  - v-cross-entropy-mcpytorch
  - v-nll-loss-cuda
  evidence:
  - src-loss-nll
  - src-loss-cu
- id: contract-nll-loss
  operator: nll_loss
  match:
    self: '1D 或 2D 的 log-probabilities；1D 时 target 必须长度为 1'
    target: '0D/1D 类别索引（Byte/Long），索引必须 < n_classes'
    weight: 'optional 1D，长度 n_classes'
    ignore_index: '整数，命中时前向输出与总权重按 0 处理，反向跳过'
  pending: []
  boundary: 'reduction=None 且 2D 时输出 [batch_size] 且 total_weight 清零；Mean 在 total_weight==0 时返回 NaN（1D 显式赋 quiet_NaN，2D 由 0/0 产生）；2D 归约使用单 block 共享内存树归约，线程数由 nll_loss_threads 限制在 32..1024。'
  semantics: '前向取 -weight[target] * input[row, target]；归约时累加负加权对数概率与权重，Mean 再除以总权重；反向在 grad_input[row, target] 写入 -weight*grad_output（Mean 先除 total_weight），ignore_index 项保持零梯度。'
  fields:
    nll_loss_threads: 'clamp(1 << round(log2(nframe/16)), 32, 1024)'
    bwd_index_t: 'uint8_t→int，int64_t→uint64_t，避免 i*ndim+t 溢出'
  variants:
  - v-nll-loss-cuda
  evidence:
  - src-loss-nll
  - src-loss-cu
- id: contract-softmax-online-lse
  operator: softmax_online_lse
  match:
    logits: 'N 维张量，softmax 沿单一 dim；MACA host_softmax 仅对 Half 支持 half_to_float'
    lse_inputs: '多 shard 的 partial output 与 lse（基 e 或基 2）'
    online_state: '每行维护 m_i、lse_i（或 d）、acc_o'
  pending: []
  boundary: 'MACA persistent softmax 以 64 位 mask 的 __reduce_max_sync/__reduce_add_sync 或 warp_reduce_64 实现 64-lane 归约；online attention 在 sub-tile 合并时先求 m_ij=max(m_i, sub_max) 再以 exp2 重标定 acc_o；全 masked 行的 score/lse 归一到 -inf；DCP LSE combine 拒绝零权重 shard 的陈旧 payload。'
  semantics: 'softmax/log_softmax 先减行最大值再求 exp 和（log_softmax 再减 log(sum)）；在线 log-sum-exp 合并使用 m_new=max(m_old, m_new) 与 lse_new=m_new+log2(exp2(lse_old-m_new)+sum(exp2(qk-m_new)))，所有中间累加使用 FP32。'
  fields:
    base2_scale: 'sm_scale_log2e = sm_scale * 1.4426950409'
    rcpf: '__builtin_mxc_rcpf(sum) 替代倒数除法'
    expf: 'MACA epilogue 使用 __expf'
  variants:
  - v-softmax-maca-persistent
  - v-online-lse-attn
  - v-dcp-lse-combine
  evidence:
  - src-persistent-softmax
  - src-softmax-cu
  - src-online-attn
  - src-dcp-lse
- id: contract-fused-router-softmax-topk
  operator: fused_router_softmax_topk
  match:
    logits: '二维 [n_rows, n_cols] 的 MoE 路由 logits'
    topk: '每行保留的专家数'
    output: '每行 top-k 概率与索引；tokens_per_expert 直方图'
  pending: []
  boundary: 'fwd_kernel_branch1_step1 以 bitonic 网络对每行排序并取 top-k，再对 top-k 做减最大值的 softmax；histogram 后用 tl.atomic_add 累加 tokens_per_expert；反向按 softmax Jacobian 计算并 scatter 到 top-k 索引。'
  semantics: '把 top-k 选择与 softmax 在单 kernel 内完成，避免中间概率矩阵写回；反向通过 J1*J2 + diag(J1*y) 形式计算每个 top-k 输出的梯度并写回稀疏索引位置。'
  fields:
    topk_softmax: 'probs = where(cols<topk, probs, -inf) 后减 max 再 exp/sum'
  variants:
  - v-fused-router-drop
  evidence:
  - src-fused-router
variants:
- id: v-vocab-embed-mcoplib
  contract: contract-vocab-parallel-embedding
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/vocab_parallel_embedding_kernels.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    input_dtypes: [int32, int64]
  selection:
    vector_width: '按 out/weight 地址 OR row_bytes 的 16/8/4/2 对齐选 uint4/uint2/uint32/uint16/uint8'
    grid: 'grid_x=min(cdiv(vecs_per_row,256),256), grid_y=min(num_tokens,4*mpc)'
  evidence:
  - src-vocab-kernel
- id: v-vocab-embed-sglang-triton
  contract: contract-vocab-parallel-embedding
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    input_dtypes: [int32, int64]
  selection:
    block_h: 'min(1024, next_power_of_2(hidden_dim))'
    num_warps: 8
    constexpr_folding: '标量区间参数设为 tl.constexpr'
  evidence:
  - src-sglang-vocab-ops
- id: v-vocab-embed-vllm-binding
  contract: contract-vocab-parallel-embedding
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: csrc/libtorch_stable/torch_bindings.cpp
  language: cpp
  backend: maca
  applicability:
    op_name: 'vocab_parallel_embedding'
  selection:
    binding: 'STABLE_TORCH_LIBRARY_IMPL(_C, CUDA, ops)'
  evidence:
  - src-vllm-bindings
  - src-vllm-ops-h
- id: v-embedding-backward-scatter
  contract: contract-embedding-backward
  repository: MetaX-MACA/mcPytorch
  source_commit: eda08b2f4982b7009704c3d53bdcacfa402e74cb
  code_path: aten/src/ATen/native/cuda/Embedding.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    fast_path: 'num_indices <= 3072 && !scale_grad_by_freq'
  selection:
    BLOCKDIMY: '16（MACA）；非 MACA 为 32'
    bounds: 'C10_LAUNCH_BOUNDS_2(1024, 4)'
    determinism: 'WARP_BALLOT 64 位 mask 选 leader 后 shared memory 串行合并，无 atomic'
  evidence:
  - src-embedding-cu
- id: v-embedding-bag-segment
  contract: contract-embedding-backward
  repository: MetaX-MACA/mcPytorch
  source_commit: eda08b2f4982b7009704c3d53bdcacfa402e74cb
  code_path: aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    NROWS_PER_THREAD: 10
  selection:
    sort: 'CUB unique_by_key + partial segments'
    partial_dtype: 'half/bf16 输入用 float32 partial'
    max_mode: 'EmbeddingBag max 反向使用 atomicAdd 并标记非确定性'
  evidence:
  - src-embedding-bwd
- id: v-cross-entropy-mcpytorch
  contract: contract-cross-entropy
  repository: MetaX-MACA/mcPytorch
  source_commit: eda08b2f4982b7009704c3d53bdcacfa402e74cb
  code_path: aten/src/ATen/native/LossNLL.cpp
  language: cpp
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    prob_target: 'log_softmax + weighted sum'
    label_smoothing: 'nll_loss_nd + smooth_loss'
    default: 'nll_loss_nd_symint(log_softmax(self))'
  evidence:
  - src-loss-nll
- id: v-nll-loss-cuda
  contract: contract-nll-loss
  repository: MetaX-MACA/mcPytorch
  source_commit: eda08b2f4982b7009704c3d53bdcacfa402e74cb
  code_path: aten/src/ATen/native/cuda/Loss.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    nll_loss_threads: 'clamp(1 << round(log2(nframe/16)), 32, 1024)'
    reduce_2d: '单 block 共享内存树归约；nthreads*sizeof(accscalar_t)*2 smem'
  evidence:
  - src-loss-cu
- id: v-softmax-maca-persistent
  contract: contract-softmax-online-lse
  repository: MetaX-MACA/mcPytorch
  source_commit: eda08b2f4982b7009704c3d53bdcacfa402e74cb
  code_path: aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    dtypes: [float, half, bfloat16]
  selection:
    reduce: '64 位 mask __reduce_max_sync/__reduce_add_sync；512 元素路径 warp_reduce<...,64>'
    opt2_nd: 'WARP_BATCH=(next_pow2<=128)?2:1；aligned_vector 加载；__expf；__builtin_mxc_rcpf'
  evidence:
  - src-persistent-softmax
  - src-softmax-cu
- id: v-online-lse-attn
  contract: contract-softmax-online-lse
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_flash_attn_fwd_with_block_score.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    scale: 'sm_scale_log2e = sm_scale * 1.4426950409'
    merge: 'm_ij=max(m_i,sub_max)；acc_o_scale=exp2(m_i-m_ij)；lse_i=m_ij+log2(exp2(lse_i-m_ij)+l_ij)'
  evidence:
  - src-online-attn
- id: v-dcp-lse-combine
  contract: contract-softmax-online-lse
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    lse: 'base e × CUDART_L2E_F 转 base-2；isnan/inf → -inf；fp32 累加；跳过零权重 shard'
  evidence:
  - src-dcp-lse
- id: v-fused-router-drop
  contract: contract-fused-router-softmax-topk
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/fused_router_drop.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    fwd: 'bitonic top-k + softmax + tl.histogram/tl.atomic_add'
    bwd: 'softmax Jacobian 后按 top-k indices scatter'
  evidence:
  - src-fused-router
claims:
- id: vocab-parallel-contract
  kind: code
  section: VocabParallelEmbedding：TP 词表区间、零填充与 all-reduce 精确性
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-vocab-kernel
  - src-vocab-test
  - src-sglang-vocab-ops
  - src-sglang-vocab-layer
  - src-vllm-bindings
  - src-vllm-ops-h
  locator: mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:1-172
  note: mcoplib kernel 单 pass 完成 range mask/id shift/int64 cast/gather/masked_fill；另一 rank 的行写零以保证 all-reduce 精确；按地址与 row_bytes 的 16/8/4/2 对齐选 uint4/uint2/uint32/uint16/uint8；grid_x=min(cdiv(vecs,256),256)、grid_y=min(num_tokens,4*mpc)；测试以 atol=0/rtol=0 验证逐位相等与 rank 求和等于全表查找；SGLang Triton 以 constexpr 折叠区间比较并断言连续/int32/int64。
- id: embedding-backward-determinism
  kind: code
  section: Embedding 反向：确定性 scatter 与非原子累加
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-embedding-cu
  - src-embedding-bwd
  - src-embedding-bag
  locator: mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:36-194
  note: MACA 下 BLOCKDIMY=16、embedding_backward_feature_kernel 用 C10_LAUNCH_BOUNDS_2(1024,4)；同目标行由 WARP_BALLOT(64 位 mask) 选 leader 并在 shared memory 串行合并后一次 grad_weight +=，无 atomic；num_indices>3072 或 scale_grad_by_freq 时走 CUB radix_sort + unique_by_key + partial segment，partial_weight 在 half/bf16 下为 fp32，sum_and_scatter 一次写回并跳过 padding_idx；EmbeddingBag max 反向因 atomicAdd 显式标记非确定性且 MACA block 为 (64,4)。
- id: cross-entropy-and-nll
  kind: code
  section: CrossEntropy 与 NLLLoss：log_softmax 组合、权重与 ignore_index
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-loss-nll
  - src-loss-cu
  locator: mcPytorch/aten/src/ATen/native/LossNLL.cpp:494-663
  note: cross_entropy_loss_symint 分三路：同形概率目标（log_softmax 后加权求和、ignore_index<0 检查、空输入 Mean = NaN）、label_smoothing>0（nll_loss_nd + smooth_loss，ignore mask 置零，按权重和或有效数归一化）、默认（nll_loss_nd_symint(log_softmax(self))）；NLL 前向 ignore_index 输出 0，2D 归约使用共享内存树与 acc_weight，Mean 0/0 产生 NaN；反向 bwd_index_t 对 int64 用 uint64 防 i*ndim+t 溢出。
- id: softmax-online-lse
  kind: code
  section: Softmax 与在线 log-sum-exp：FP32 累加与稳定合并
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-persistent-softmax
  - src-softmax-cu
  - src-online-attn
  - src-dcp-lse
  locator: mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:360-455
  note: MACA PersistentSoftmax 以 64 位 mask 的 __reduce_max_sync/__reduce_add_sync 或 warp_reduce<...,64> 归约，softmax_warp_forward_opt2_nd 使用 aligned_vector 加载、__expf、__builtin_mxc_rcpf(sum)，log_softmax 用 __logf 后 x-max-logsum；online attention 以 sm_scale*1.4426950409 转 base-2，m_ij=max(m_i,sub_max)、p=exp2(qk-m_ij)、acc_o_scale=exp2(m_i-m_ij)、lse_i=m_ij+log2(exp2(lse_i-m_ij)+l_ij)，全 masked→-inf；DCP LSE combine 在 fp32 中 exp2f 归一化并跳过零权重 shard。
- id: fused-router-loss
  kind: code
  section: Fused loss/router 与 MACA softmax 变体
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-fused-router
  - src-softmax-cu
  - src-persistent-softmax
  locator: mcoplib/mcoplib/fused_router_drop.py:78-159
  note: fused_router_drop 前向用 bitonic 排序取 top-k、减 max 后 exp/sum 做 softmax、tl.histogram + tl.atomic_add 累加 tokens_per_expert；反向按 softmax Jacobian 计算并 scatter 到 indices；MACA SoftMax.cu 对 float softmax epilogue 与 log-softmax backward 使用 __expf，backward opt2_no_shm 在 warp_num==2 且对齐/整除时启用，否则走通用 cunn_SoftMaxBackward。
- id: boundaries
  kind: declaration
  section: 未决条件
  scope:
    platforms:
    - any
  evidence:
  - src-loss-nll
  - src-embedding-cu
  - src-sglang-vocab-layer
  locator: mcPytorch/aten/src/ATen/native/LossNLL.cpp:628-663
  note: 固定源中 cross_entropy 是 log_softmax 与 nll_loss/加权求和的组合，不是单 kernel 融合损失；vocab-parallel 融合核的 all-reduce 精确性依赖“未命中行写零”的契约与调用方后接 all-reduce；mcPytorch Embedding 反向后端按设备与规模在两条路径间切换。
gaps:
- 固定快照没有单一 fused cross_entropy kernel；所谓 fused loss 仅指 log_softmax+nll 的组合以及 mcoplib 的 fused_router_drop / DCP LSE reduce 等专用融合片段，不能声称存在通用单 kernel CE。
- mcoplib vocab_parallel_embedding 的 all-reduce 后处理不在该 kernel 文件内，需由调用方（vLLM/SGLang 层）保证；本卡仅验证 rank 求和等于全表查找的单元测试口径。
- Embedding 的 max 模式反向使用 atomicAdd 并显式告警非确定性；本卡未评估其在训练收敛中的影响。
- 本卡未上机复测数值精度或性能；所有阈值、shape 与派发条件均为源码级事实。
---

## VocabParallelEmbedding：TP 词表区间、零填充与 all-reduce 精确性

### 问题分解与融合动机

`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu` 的头部注释说明：TP>1 时每个 rank 只拥有词表切片，eager 路径需要 range mask、id shift、int64 cast、gather 与 masked_fill 五次操作；融合 kernel 一次完成全部，并把“属于其他 rank 的行”写成零，从而使后续 all-reduce 精确（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:4-12`）。由于 gather 是纯行拷贝，模板以 byte-vector 类型而非值类型实例化，对任意 embedding dtype 通用（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:10-12`）。

### 区间与行号映射

kernel 逐 token 计算两个布尔窗口（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:45-65`）：

```text
in_org   = org_start <= id < org_end
in_added = added_start <= id < added_end
row      = in_org ? id - org_start : id + added_row_offset
```

- 命中任一窗口时按行拷贝 `weight[row]` 到 `out[token]`；否则写零向量，注释明确“token 属于其他 rank 的 shard：贡献零”（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:52-65`）。
- `added_row_offset` 在主机侧计算为 `org_vocab_end_index - org_vocab_start_index + num_org_vocab_padding - added_vocab_start_index`，用于把 added-vocab（LoRA）id 映射到本地行，镜像 `get_masked_input_and_mask()`（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:148-153`）。

SGLang Triton 版本使用等价但符号更直观的偏移（`sglang/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py:27-53`）：

- `added_offset = added_vocab_start_index - (org_vocab_end_index - org_vocab_start_index) - num_org_vocab_padding`
- `local_id = tl.where(org_vocab_mask, token - org_vocab_start_index, token - added_offset)`
- `local_id = tl.where(valid, local_id, 0)`，并以 `mask=col_mask & valid, other=0.0` 加载，命中无效时输出零（`sglang/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py:32-53`）。

### 向量宽度、网格与调用契约

mcoplib 主机入口 `vocab_parallel_embedding`（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:125-172`）：

- 检查 `weight`/`out` 均为 2D、共享 embedding 维、`out.size(0) == input_ids.numel()`、同 dtype、三者连续；`num_tokens == 0` 直接返回。
- `row_bytes = weight.size(1) * weight.element_size()`；`dispatch_vec_width` 把 `out_ptr | weight_ptr | row_bytes` 的地址 OR 值按 16/8/4/2 对齐派发 `uint4`/`uint2`/`uint32_t`/`uint16_t`/`uint8_t`（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:99-121`）。
- `input_ids` 支持 `int64`（Long）与 `int32`（Int），其他类型 `TORCH_CHECK` 拒绝（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:158-171`）。
- 启动参数：`kBlockThreads = 256`、`kTokenWaves = 4`、`grid_x = min(cdiv(vecs_per_row, 256), 256)`、`grid_y = min(num_tokens, 4 * multiProcessorCount)`（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:27-30`；`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:75-89`）。kernel 内 token 沿 `gridDim.y` 跨步、向量沿 `gridDim.x * blockDim.x` 跨步（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:41-66`）。
- vLLM-metax 以 `vocab_parallel_embedding(Tensor! out, Tensor input_ids, Tensor weight, ...)` 注册为 `_C` 的 CUDA 实现，C++ 声明在 `ops.h`（`vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:772-799`；`vLLM-metax/csrc/libtorch_stable/ops.h:809-815`）。

SGLang Triton 层把标量区间参数设为 `tl.constexpr`，注释说明这样可让编译器把窗口比较折叠为单一范围检查，大 token 数下实测约快 5%，代价是每层在 warmup 编译一次（`sglang/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py:13-26`）。主机侧断言 `input_.is_cuda`、连续、int32/int64，weight 2D 且 `stride(1)==1`；`block_h = min(1024, next_pow2(hidden_dim))`，`grid = (n_tokens, cdiv(hidden_dim, block_h))`，`num_warps=8`，空 token 提前返回（`sglang/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py:65-95`）。

### 分片布局与测试口径

SGLang 层 `VocabParallelEmbedding` 的布局契约（`sglang/python/sglang/srt/layers/vocab_parallel_embedding.py:57-75`；`sglang/python/sglang/srt/layers/vocab_parallel_embedding.py:188-300`）：

- `pad_vocab_size(vocab_size, pad_to=64)` 向上取整到 64 的倍数；`vocab_range_from_global_vocab_size` 把全局词表按 TP 均分。
- `VocabParallelEmbeddingShardIndices` 同时记录 `padded_*` 与未加 padding 的 `org_*`/`added_*` 区间，并对 padding 归属做一致性断言（`sglang/python/sglang/srt/layers/vocab_parallel_embedding.py:79-136`）。
- `get_masked_input_and_mask` 用 `torch.compile` 融合点式操作，返回 `input_` 与 `~vocab_mask`（`sglang/python/sglang/srt/layers/vocab_parallel_embedding.py:138-163`）。
- 若 `pad_vocab_size(org_vocab_size, padding_size) % tp_size != 0`，则 `padding_size *= tp_size`；`org_vocab_size_padded` 与 `num_embeddings_padded` 分别对原始词表与加入 LoRA 后的总词表取整；`use_presharded_weights` 时断言 `num_added_embeddings == 0`（`sglang/python/sglang/srt/layers/vocab_parallel_embedding.py:272-300`）。

mcoplib 单元测试给出精确性口径（`mcoplib/unit_test/test_vocab_parallel_embedding.py:25-177`）：

- `_pad_vocab_size(vocab_size, pad=64)`；`_shard_indices` 计算 `org_start/org_end`、`added_start/added_end` 与 `num_org_vocab_padding`（`mcoplib/unit_test/test_vocab_parallel_embedding.py:25-61`）。
- `test_matches_masked_gather` 对 `tp_size∈{2,4,8}`、`(vocab_size, org_vocab_size)∈{(128256,128256),(32256,32000)}`、hidden∈{4096,3584}、id dtype int32/int64 逐 rank 对比 fused 与 masked reference，使用 `atol=0.0, rtol=0.0`（`mcoplib/unit_test/test_vocab_parallel_embedding.py:128-152`）。
- `test_rank_sum_is_full_lookup` 把所有 rank 的 fused 输出求和，与 `full_table[ids]` 做逐位相等比较（`mcoplib/unit_test/test_vocab_parallel_embedding.py:155-177`）。

## Embedding 反向：确定性 scatter 与非原子累加

### path 选择与两套实现

`embedding_dense_backward_cuda`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:245-336`）：

- 当 `num_indices <= 3072 && !scale_grad_by_freq` 时走 `embedding_backward_feature_kernel`：`grad_weight` 先 `at::zeros`，`grid = ceil_div(stride, warp_size)`，`block = (warp_size, BLOCKDIMY)`，动态共享内存大小为 `accscalar_t*warp_size*BLOCKDIMY + int*warp_size*BLOCKDIMY`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:259-289`）。
- 否则用 CUB `radix_sort_pairs` 对 indices 排序并保留原位置 `orig_indices`；若 `scale_grad_by_freq`，先 `inclusive_sum_by_key` 得到出现序号，再反向 `inclusive_scan_by_key` 取 max 得到每行最终计数（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:292-332`），最后调用 `embedding_backward_cuda_kernel`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:334-335`）。

### 特征核：无 atomic 的匹配组

`embedding_backward_feature_kernel`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:42-132`）：

- MACA 编译分支定义 `BLOCKDIMY = 16`（非 MACA 为 32），并以 `C10_LAUNCH_BOUNDS_2(1024, 4)` 限制 launch（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:36-48`）。
- 每轮 block 协同加载最多 1024 个 indices 到 shared memory，随后按 `blockDim.y` 分块处理；每个 warp 把对应行的 grad 读入 `my_s`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:66-91`）。
- 为避免非确定性，用 `WARP_BALLOT` 检查同 chunk 内是否有其他 warp 指向同一 `dst_row`；MACA 分支使用 64 位 `unsigned long long` mask 与 `__ffsll`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:95-123`）。最低编号 warp 被选为 leader，在 shared memory 中串行累加同组数据，最后仅 leader 执行一次 `grad_weight[dst_row*stride + f] += ...`，**不使用 atomicAdd**（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:113-128`）。`padding_idx` 的行被跳过（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:90-100`）。

### 通用核：排序 + 分段累加

`embedding_backward_kernel` 走 warp-grain 的重复项合并：`idx = blockIdx.x * 4 + threadIdx.y`，每个 warp 处理一个输入，若与前一个输入相同则退出，后续相同值由当前 warp 循环吸收；每线程 grain `SZ = 4`；`scale = count ? 1/count[idx] : 1.0`；累加后写回 `grad_weight`（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:135-194`）。

`EmbeddingBackwardKernel.cu` 是 EmbeddingBag 与通用分段的路径（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:26-343`）：

- `NROWS_PER_THREAD = 10`，注释说明该值影响占用率：过大使 final sum 的 block 太小，过小使第一步 block 处理行数过多（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:30-35`）。
- host 侧先 CUB `unique_by_key` 把排序索引压缩为 segment（每 segment 对应一个唯一目标行），再计算 `partials_per_segment = ceil_div(size, NROWS_PER_THREAD)`、`exclusive_sum` 与 `partial_segment_offset`（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:219-281`）。
- 第一阶段 `compute_grad_weight` / `compute_grad_weight_bags` 用 `acc_type<scalar_t,true>` 累加 `gradient * scale`（bag 路径还处理 `mode_mean` 的 `/bag_size` 与 `per_sample_weights`），写入 `grad_weight_per_segment`（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:78-154`）。
- 对 half/bf16 输入，`grad_weight_per_segment` 显式分配为 `at::kFloat`，注释写明“为数值稳定，partial 的 dtype 应匹配 acc_type”（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:288-299`）。
- 第二阶段 `sum_and_scatter` 对每个 segment 汇总所有 partial，若 `target_row != padding_idx` 则一次写入 `gradWeight[target_row*stride + startFeature] = weight`，同样不使用 atomic（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:156-188`）。
- 网格与线程：`warp_size` 取 `at::cuda::warp_size()`，`stride_warped = ceil_div(stride, warp_size) * warp_size`，`block = min(stride_warped, MAX_BLOCK_SIZE)`，`grid = ceil_div(max_partial_segment * stride_warped, block)`；最终 scatter 网格按 `max_segments * stride_warped` 计算（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:283-286`；`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBackwardKernel.cu:327-340`）。

### EmbeddingBag 的例外

- `EmbeddingBag.cu` 的 sum/mean 反向同样先 `radix_sort_pairs`，并按 `scale_grad_by_freq` 计算 `count`（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBag.cu:200-235`）。
- **max 模式反向仍使用 `atomicAdd`**：host 侧显式调用 `globalContext().alertNotDeterministic("embedding_bag_backward_cuda_max")`，注释写明“Nondeterministic because of atomicAdd usage”（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBag.cu:275-281`）。MACA 分支 block 为 `(64, 4)`，非 MACA 为 `(32, 8)`（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBag.cu:291-295`）；forward 的 block 也采用 `(64, 4)`（`mcPytorch/aten/src/ATen/native/cuda/EmbeddingBag.cu:400-405`）。

## CrossEntropy 与 NLLLoss：log_softmax 组合、权重与 ignore_index

### CrossEntropy 的三条路径

`cross_entropy_loss_symint`（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:628-663`）：

1. **概率目标**（`self.sym_sizes() == target.sym_sizes()`）：要求 target 为浮点类型，且 `ignore_index < 0`（否则报错：`ignore_index is not supported for floating point target`）；调用 `cross_entropy_loss_prob_target`（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:636-645`）。
2. **label smoothing > 0**：要求 `label_smoothing <= 1.0`，调用 `cross_entropy_loss_label_smoothing`（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:646-652`）。
3. **默认**：`at::nll_loss_nd_symint(at::log_softmax(self, class_dim, self.scalar_type()), target, weight, reduction, ignore_index)`（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:653-661`）。

概率目标实现（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:494-560`）：

- `input = at::log_softmax(self, class_dim, self.scalar_type())`。
- `label_smoothing > 0` 时把 `target_` 变为 `target_*(1-ls) + ls/n_classes`，否则直接用 `target_`。
- 有 `weight` 时广播到 class 维，按 reduction 计算 `-(input * target * weight_).sum()`：Mean 除以 `input.sym_numel() / n_classes`，空输入 Mean 返回 NaN；Sum 直接求和；None 沿 class 维求和。
- 无 `weight` 时同形但不乘权重；Mean 空输入同样返回 NaN。

label smoothing 实现（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:562-626`）：

- 先算 `input = log_softmax(...)` 与 `nllloss = nll_loss_nd_symint(input, target, weight, reduction, ignore_index)`。
- `smooth_loss = -(input * weight_).sum(class_dim)`（或 `-input.sum(class_dim)`），对 `target == ignore_index` 位置 `masked_fill_(..., 0.0)`。
- Mean 时若无 weight，用 `~ignore_mask` 的有效样本数归一化；有 weight 用目标权重和归一化（注释说明为与 `nll_loss_nd` 一致）；Sum/None 对应求和/逐元素返回。
- 最终返回 `(1 - label_smoothing) * nllloss + ret * (label_smoothing / n_classes)`。

### NLLLoss 前向

meta 检查（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:36-85`）：input 必须 1D 或 2D，target 0D/1D；1D input 时 target 长度必须为 1；2D 时 `self.size(0) == target.size(0)`；weight 若定义必须 1D 且 `numel() == n_classes`；reduction None 且 2D 输出 `[batch_size]`，否则输出标量并额外输出标量 `total_weight`。

CUDA kernel（`mcPyTorch` 源码位于 `mcPytorch/aten/src/ATen/native/cuda/Loss.cu`）：

- `nll_loss_threads(nframe) = clamp(1 << round(log2(nframe/16)), 32, 1024)`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:148-150`）。
- no-reduce：`ignore_index` 命中写 0；否则 `CHECK_INDEX_IN_CLASS` 后 `output = -cur_weight * input[index][cur_target]`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:165-185`）。
- 1D 归约：`t == ignore_index` 时 `output = 0, total_weight = 0`；否则 `total_weight = weight[t]`（或 1），Mean 且 `cur_weight == 0` 显式 `quiet_NaN`，否则 `-input[t]` 或 `-cur_weight * input[t]`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:187-221`）。
- 2D 归约：共享内存 `sh_inputs[blockDim.x]` 与 `acc_weight[blockDim.x]`，按 `i += blockDim.x` 遍历 nframe，ignore 项跳过，`sh_inputs[threadIdx.x] -= input[i*ndim+t] * cur_weight` 与 `acc_weight += cur_weight`；随后树形归约；`total_weight = acc_weight[0]`，Mean 为 `sh_inputs[0] / acc_weight[0]`（权重全 0 时产生 0/0 NaN）（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:223-271`）。
- launch 守卫：reduction=None 且 2D 时 `batch_size == 0` 直接返回；target 为空时 Mean 填 NaN、其余填 0 并清零 total_weight；1D 用单线程；2D 用 `nthreads = nll_loss_threads(input.size(0))`，共享内存 `nthreads * sizeof(accscalar_t) * 2`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:290-400`）。

### NLLLoss 反向

- no-reduce：`grad_input[index][cur_target] = -weight * grad_output[index]`，ignore 跳过（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:405-424`）。
- 归约公共梯度：`grad = -(size_average ? *grad_output / *total_weight : *grad_output)`（1D 与 2D 相同）（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:427-443`；`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:449-477`）。
- 2D 反向索引使用 `bwd_index_t`（uint8→int，int64→uint64）以避免 `i*ndim + t` 溢出；写入 `grad_input[index] = weights ? weights[t]*grad : grad`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:445-476`）。
- launch 侧同样有 `batch_size == 0` 守卫、1D 单线程、2D 使用 `nll_loss_threads`（`mcPytorch/aten/src/ATen/native/cuda/Loss.cu:499-583`）。

## Softmax 与在线 log-sum-exp：FP32 累加与稳定合并

### MACA PersistentSoftmax 的 64-lane 归约

`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh`：

- `warp_reduce<..., Max>` 使用 `__reduce_max_sync(0xffffffffffffffff, sum[i])`，`Add` 使用 `__reduce_add_sync(0xffffffffffffffff, sum[i])`，mask 为 64 位全 1（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:1-19`）。另有 32/4/8 线程的 shuffle 变体（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:34-71`）。
- `softmax_warp_forward_opt2_nd`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:73-225`）：
  - `WARP_SIZE = min(next_power_of_two, C10_WARP_SIZE)`，`WARP_ITERATIONS = next_power_of_two / WARP_SIZE`，`WARP_BATCH = (next_power_of_two <= 128) ? 2 : 1`。
  - 加载使用 `aligned_vector<input_t, vec>`；向量元素数满足 `vec * sizeof(input_t) <= 128`（half→8、float→4、double→2）。
  - 行最大值由 `warp_reduce<..., Max>` 求出；`__expf(elements - max)` 累加后用 `__builtin_mxc_rcpf(sum[i])`；log_softmax 分支再 `__logf(sum)` 并输出 `elements - max - sum`，普通 softmax 输出 `elements * rcpf_sum`；越界元素按 `element_index < element_count` 跳过写回。
- `softmax_warp_forward_512_half_bhalf` 每线程 8 个元素、128-bit 加载/store，`warp_reduce` 宽度 64（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:227-294`）；`softmax_warp_forward_512_float32` 每线程 4+4 元素、64-lane 归约（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:297-360`）。

### SoftMax.cu 的 MACA 分派

- MACA 下 log-softmax 反向 epilogue 用 `__expf(static_cast<float>(output))`；float softmax 前向 epilogue 也用 `__expf`；非 MACA 用 `std::exp`（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:54-98`）。
- `host_softmax` 的 MACA 分支：`half_to_float` 仅支持 Half 类型；输入转为连续、处理 0D 与 dim 规范化，并可通过 debug 开关打印 shape/stride（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1139-1164`）。
- 前向分派在 MACA 下计算 `warp_num = block.x / C10_WARP_SIZE`、`share_size = sizeof(accscalar_t) * warp_num`、`packs_num = (dim_size/ILP) / block_size`、`packs_rem = (dim_size/ILP) % block_size`；只有当 `ip_aligned && op_aligned && !(packs_rem && disable_softmax_opt)` 时才走 no-shm opt 路径，并按 `warp_num`（8/4/2/1）与 `packs_num`（4/3/2/1）分派具体模板（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1581-1620`）。
- 反向在 `!disable_softmax_backward_opt && dim_size % ILP == 0 && (dim_size/ILP) % block.x == 0 && warp_num == 2` 且三个指针均对齐时走 `cunn_SoftMaxBackward_opt2_no_shm`，否则 MACA 走通用 `cunn_SoftMaxBackward`（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1930-1953`）。

### 在线 log-sum-exp：attention sub-tile 合并

`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:275-455`）：

- 入口把 scale 预乘 `1.4426950409`（log2e）得到 `sm_scale_log2e`，使后续全部使用 `exp2`/`log2`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:280-281`）。
- 每个 sub-tile 计算 `qk = tl.dot(q, k) * sm_scale_log2e`，按因果与 `pos_mask` 掩码后置 `-inf`，求 `sub_max = max(qk, axis=1)`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:389-395`）。
- 单 tile 的 lse 为 `sub_max + log2(sum(exp2(qk - sub_max)))`，若 `sub_max == -inf` 则置 `-inf`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:396-403`）。
- 跨 sub-tile 合并：`new_m = max(blk_lse_m, sub_max)`，`blk_lse_s = blk_lse_s * exp2(blk_lse_m - new_m) + sum(exp2(qk - new_m))`，然后更新 `blk_lse_m = new_m`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:407-412`）。
- online softmax 状态：`m_ij = max(m_i, sub_max)`、`p = exp2(qk - m_ij)`、`l_ij = sum(p)`、`acc_o_scale = exp2(m_i - m_ij)`、`acc_o = acc_o * acc_o_scale`，加载 V 后 `acc_o += dot(p, v)`，更新 `m_i = m_ij` 与 `lse_i = m_ij + log2(exp2(lse_i - m_ij) + l_ij)`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:413-434`）。
- 全 masked block 的 `score` 若出现 NaN 则夹到 `-inf`，最终输出前 `acc_o = acc_o * exp2(m_i - lse_i)`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:435-455`）。

### DCP 直连 A2A 的 LSE 合并

`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu` 的 `wait_lse_combine_kernel` 注释为“Form stable base-2 LSE weights and combine in FP32”（`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu:139-146`）：

- 逐 rank 等待 signal 后读 `received_lse`；`isnan(value) || value == CUDART_INF_F` 都归一为 `-CUDART_INF_F`；若 LSE 以 e 为底则乘 `CUDART_L2E_F` 转 base-2；求 `lse_max`（`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu:155-181`）。
- 若 `lse_max == -inf` 则置 0；`lse_sum = sum(exp2f(weights - lse_max))`，`inverse_lse_sum = 1/lse_sum`（若和>0），再把每个 rank 权重归一为 `exp2f(w - lse_max) * inverse_lse_sum`（`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu:182-194`）。
- 输出合并时显式跳过 `weight == 0.0f` 的 shard（注释：空 shard 可能留有陈旧 payload），以 `accumulator += to_float(received_output) * weight` 在 fp32 累加后转回 `scalar_t`（`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu:198-216`）。

## Fused loss/router 与 MACA softmax 变体

### fused_router_drop

`mcoplib/mcoplib/fused_router_drop.py` 是 MoE 路由 top-k + softmax 的融合实现（`mcoplib/mcoplib/fused_router_drop.py:78-159`）：

- 前向 kernel 以 `for row_idx in tl.range(row_start, NUM_PROGRAMS, row_step, num_stages=num_stages)` 做持久循环；对每行调用 bitonic `argsort` 取 top-k，将非 top-k 列置 `-inf`，再 `row_ = probs - max`、`numerator = exp(row_)`、`softmax_output = numerator / sum`（`mcoplib/mcoplib/fused_router_drop.py:78-103`）。
- 直方图：`tl.histogram(ids.reshape(BLOCK_SIZE), N_COLS)` 后以 `tl.atomic_add(tokens_per_expert_ptr + col_offsets_cols, test_tensor)` 累加到每专家计数（`mcoplib/mcoplib/fused_router_drop.py:105-109`）。
- 反向：`J1 = loss_vec[:,None,:]`，`J2_bef = -y.permute(0,2,1) * y`，`softmax_bwd = sum(J1.permute(0,2,1) * J2_bef, axis=-2) + (J1 * y).reshape(...)`，再按 `indices + row_offset * N_COLS` scatter 到稀疏梯度缓冲（`mcoplib/mcoplib/fused_router_drop.py:121-158`）。

### MACA 侧 loss/softmax 的组合边界

固定快照中与损失相关的“融合”有两类，但都不是通用单 kernel cross entropy：

1. **组合式**：`cross_entropy` 始终由 `log_softmax` + `nll_loss_nd`（或概率目标的加权求和）组成，见前述 `LossNLL.cpp` 三条路径（`mcPytorch/aten/src/ATen/native/LossNLL.cpp:628-663`）。
2. **专用融合片段**：`fused_router_drop` 把 top-k + softmax + 反向 Jacobian 融合（`mcoplib/mcoplib/fused_router_drop.py:78-159`）；`dcp_direct_a2a_lse_reduce` 把多 rank LSE 归一化与输出合并融合为 FP32 归约（`mcoplib/op/vllm/attention/dcp_utils/dcp_direct_a2a_lse_reduce.cu:139-217`）。

## 未决条件

- **不存在通用 fused cross_entropy kernel**：本卡只验证了 `log_softmax` 与 `nll_loss` 的组合契约，以及专用融合片段；若下游需要单 kernel CE，需另行实现并验证，不能引用本卡作为已有实现的证明。
- **all-reduce 不在 vocab-parallel kernel 内**：零填充保证的是后续 all-reduce 的数学精确性；通信调用、分组（TP 或 attention-TP）与 dtype 转换由 vLLM/SGLang 层负责，本卡未验证跨 rank 通信本身。
- **EmbeddingBag max 非确定性**：其反向使用 atomicAdd 并显式告警；本卡未量化对训练或推理路由梯度的影响。
- **MACA softmax 的 `__expf`/`__builtin_mxc_rcpf` 数值误差**：本卡只记录源码替换事实，未验证近似函数在具体模型 logits 范围下的精度。
- 关联阅读：`../operators/sampling.md`、`../operators/reduction-scan.md`、`../optimizations/maca-reduce-norm-softmax-topk-collectives.md`。
