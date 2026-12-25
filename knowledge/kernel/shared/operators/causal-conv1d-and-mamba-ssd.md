---
type: Operator
title: causal_conv1d 与 Mamba2 SSD 算子契约：状态布局、pad slot、chunk 流水与数值不变量
description: 覆盖 mcoplib/SGLang Triton causal_conv1d、SGLang JIT causal_conv1d、Mamba2 SSD 五步流水（chunk cumsum、chunk_state、state_passing、bmm、chunk_scan）与 mamba_ssm 解码 selective_scan 的布局、状态、pad_slot、连续批处理与数值契约。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.model_architecture
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-conv1d-mcoplib
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L1-L916
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: src-conv1d-sglang-jit
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/causal_conv1d.py#L1-L106
  locator: python/sglang/kernels/ops/mamba/causal_conv1d.py
  role: implementation
- key: src-conv1d-sglang-triton
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py#L15-L590
  locator: python/sglang/kernels/ops/mamba/causal_conv1d_triton.py
  role: implementation
- key: src-ssd-combined
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py#L55-L190
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py
  role: implementation
- key: src-ssd-scan
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L470-L700
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  role: implementation
- key: src-ssd-state
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L37-L755
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: src-ssd-bmm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py#L80-L276
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py
  role: implementation
- key: src-ssd-passing
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py#L34-L281
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py
  role: implementation
- key: src-mamba-ssm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py#L16-L518
  locator: python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py
  role: implementation
- key: src-vllm-selective
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L19-L444
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: src-vllm-scan-h
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan.h#L20-L214
  locator: csrc/libtorch_stable/mamba/selective_scan.h
  role: header
aliases:
- causal conv1d mamba ssd
- ssd chunk scan state passing
- mamba2 causal_conv1d kernel contract
- mamba ssd chunk state layout
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: contract-causal-conv1d
  operator: causal_conv1d
  match:
    input_layout: 'x: (dim, cu_seq_len) 或 (batch, dim, seqlen)，要求 channel-last（stride(0)==1 或 stride(1)==1 且另一维为 1）'
    weight_shape: '(dim, width)，stride(1)==1；mcoplib 验证路径要求 width==4'
    state_layout: 'conv_states[num_cache_lines, dim, width-1] 或末维 >= width-1；按 cache_indices[seq] 取行'
    activation: 'None | silu | swish'
  pending: []
  boundary: 'mcoplib Triton 前向仅针对 width=4 给出专用 streaming kernel 与 C500 形状策略；SGLang Triton 通用宽度为 width-1<=conv_states.shape[2]；SGLang JIT 路径 in-place 修改 x 与 conv_states。'
  semantics: 'causal depthwise conv1d：对每个序列按历史状态 + 当前 token 做 width 宽度卷积，输出可选 SiLU；conv_states 左移并写入新 token；pad_slot_id 命中的序列直接跳过不更新状态。'
  fields:
    state_len: 'width - 1'
    pad_slot_id: '-1（mcoplib 与 SGLang Triton 常量）'
    inplace: 'SGLang JIT custom op 修改 x/conv_states；Triton 写入 out 并 in-place 更新 conv_states'
  variants:
  - v-mcoplib-conv1d-c500
  - v-sglang-conv1d-jit
  - v-sglang-conv1d-triton
  evidence:
  - src-conv1d-mcoplib
  - src-conv1d-sglang-jit
  - src-conv1d-sglang-triton
- id: contract-mamba-ssd-chunk-scan
  operator: mamba_ssd_chunk_scan
  match:
    x: '(batch, seqlen, nheads, headdim)'
    C: '(batch, seqlen, ngroups, dstate)，nheads % ngroups == 0'
    cb: '(batch, nchunks, ngroups, chunk_size, chunk_size)'
    dt_and_dA: '(batch, nheads, nchunks, chunk_size)'
    states: '(batch, nchunks, nheads, headdim, dstate)'
    D: '(nheads, headdim) 或 (nheads,)'
    z: 'optional，形状同 x'
  pending: []
  boundary: 'seq_idx 与 initial_states 同时存在时要求 batch==1 且提供 chunk_indices/chunk_offsets；有 z 时额外分配与 out 同 stride 的 out_x。'
  semantics: '对每个 chunk 计算 CB*exp(dA_m-dA_k)*dt 的因果对角线块贡献，累加跨 chunk 状态项，可选 D 残差与 z*sigmoid(z) 门，写回 out。'
  fields:
    chunk_size: '需为 2 的整数次幂（上层管线约束）'
    BLOCK_SIZE_DSTATE: 'max(next_power_of_2(dstate), 16)'
  variants:
  - v-ssd-chunk-scan-sglang
  evidence:
  - src-ssd-scan
  - src-ssd-combined
- id: contract-mamba-ssd-chunk-state
  operator: mamba_ssd_chunk_state
  match:
    B: '(batch, seqlen, ngroups, dstate)'
    x: '(batch, seqlen, nheads, headdim)'
    dt: '(batch, nheads, nchunks, chunk_size)'
    dA_cumsum: '(batch, nheads, nchunks, chunk_size)'
    states: '(batch, nchunks, nheads, headdim, dstate)'
  pending: []
  boundary: 'states_in_fp32 默认 True，输出状态为 float32；chunk_state_varlen 走单独的 varlen 包裹。'
  semantics: '按 chunk 对 dt*A 做 cumsum 后构造 chunk 内状态贡献，为 state_passing 与 chunk_scan 提供低秩分解的 B 项。'
  fields:
    states_dtype: 'float32（默认）'
  variants:
  - v-ssd-chunk-state-sglang
  evidence:
  - src-ssd-state
  - src-ssd-combined
- id: contract-mamba-ssd-chunk-cumsum
  operator: mamba_ssd_chunk_cumsum
  match:
    dt: '(batch, seqlen, nheads)'
    A: '(nheads,)'
    dt_bias: 'optional (nheads,)'
    dt_limit: '默认 (0.0, inf)'
  pending: []
  boundary: 'dt_out 与 dA_cumsum 均分配为 float32；dt 超过 chunk_size 的范围按 chunk_size_limit 掩码置 0。'
  semantics: 'dt = dt + dt_bias；dt_softplus 为真时 dt<=20 用 softplus；随后 clamp 到 dt_limit；dt_out 与 dA = dt*A 的 chunk 内 cumsum 均以 fp32 写回。'
  fields:
    softplus_threshold: '20.0'
    dtype: 'float32'
  variants:
  - v-ssd-chunk-state-sglang
  evidence:
  - src-ssd-state
- id: contract-mamba-ssd-bmm
  operator: mamba_ssd_bmm
  match:
    a: '(batch, seqlen, k) 或 (batch, seqlen, ngroups, k)'
    b: '与 a 同形状'
    seq_idx: 'optional (batch, seqlen)'
  pending: []
  boundary: 'causal=True 时仅保证 i<=j 的元素正确；seq_idx[i]!=seq_idx[j] 的输出被清零；dot_dtype 取 bf16/fp16/fp32 中与输入匹配的最高精度档。'
  semantics: '按 chunk 计算 C^T B 的块内乘积，输出 (batch, nchunks, [ngroups,] chunk_size, chunk_size)。'
  fields:
    output_dtype: '默认 a.dtype；连续管线传 torch.float32 给 chunk_scan 的 CB'
  variants:
  - v-ssd-bmm-sglang
  evidence:
  - src-ssd-bmm
  - src-ssd-combined
- id: contract-mamba-ssd-state-passing
  operator: mamba_ssd_state_passing
  match:
    states: '(batch, nchunks, nheads, dim)'
    dA_cumsum: '(batch, nheads, nchunks, chunk_size)'
    initial_states: '常规 batch (batch, nheads, dim)；连续 batch 需 seq_idx 与 chunk_offsets'
  pending: []
  boundary: 'final_states 恒为 float32；输出 out 默认继承 states.dtype 或由 out_dtype 覆盖；连续批处理必须同时提供 seq_idx 与 chunk_offsets，否则 assert 失败。'
  semantics: '跨 chunk 传播状态：chunk 内累积衰减 exp(dA_cumsum 末值)，按 seq_idx 检测序列边界并在边界切换到 initial_states；输出每 chunk 起始状态与最终状态。'
  fields:
    final_states_dtype: 'float32'
    grid: '(cdiv(dim, BLOCK_SIZE), batch, nheads)'
  variants:
  - v-ssd-state-passing-sglang
  evidence:
  - src-ssd-passing
  - src-ssd-combined
- id: contract-mamba-ssm-selective-scan
  operator: mamba_ssm_selective_scan
  match:
    state: '(batch, nheads, dim, dstate)，3D 输入自动 unsqueeze'
    x: '(batch, T, nheads, dim)'
    dt: '形状同 x'
    A: '(nheads, dim, dstate)'
    B_C: '(batch, T, ngroups, dstate)，C 与 B 同形状，nheads % ngroups == 0'
    D: 'optional (nheads, dim)；dt_bias optional (nheads, dim)'
    state_batch_indices: 'optional (batch,)'
  pending: []
  boundary: 'enable_stochastic_rounding 要求 state.dtype == float16；vLLM-metax C++ selective_scan 支持 input/weight/state 的 bf16/fp16/fp32 组合，权重类型权重为 float；两种实现都要求 delta_softplus 在 dt<=20 时做 softplus。'
  semantics: '单步/多步 selective scan：state 按 exp(dt*A) 衰减并加上 dt*u*B 的输入项，输出 y = C*state + D*u（可选 z 门），更新 state；支持连续批处理 cache slot、变长序列与中间状态缓存。'
  fields:
    softplus_threshold: '20.0'
    MAX_DSTATE: '256（vLLM-metax C++）'
  variants:
  - v-mamba-ssm-sglang
  - v-mamba-ssm-vllm-metax
  evidence:
  - src-mamba-ssm
  - src-vllm-selective
  - src-vllm-scan-h
variants:
- id: v-mcoplib-conv1d-c500
  contract: contract-causal-conv1d
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_causal_conv1d_fwd.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550]
    kernel_width: 4
    layout: channel-last
  selection:
    c500_short_seq: 'max_seq_len<=32 → BLOCK_M=8, BLOCK_N=256, num_warps=4'
    c500_decode_dim24576: 'max_seq_len<=64 且 dim==24576 → BLOCK_M=16, BLOCK_N=256, num_warps=2'
    c500_long_prefill: '其余 C500 → BLOCK_M=32, BLOCK_N=512, num_warps=4'
    non_c500: 'BLOCK_M=32, BLOCK_N=512, num_warps=2'
  evidence:
  - src-conv1d-mcoplib
- id: v-sglang-conv1d-jit
  contract: contract-causal-conv1d
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/causal_conv1d.py
  language: cuda
  backend: maca
  applicability:
    dtypes: [float16, bfloat16, float32]
    mutates: [x, conv_states]
  selection:
    math_mode: '仅 (9,0) 使用 fast_math，其余 precise_math'
  evidence:
  - src-conv1d-sglang-jit
- id: v-sglang-conv1d-triton
  contract: contract-causal-conv1d
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/causal_conv1d_triton.py
  language: triton
  backend: maca
  applicability:
    layout: channel-last
    block_m: 8
    block_n: 256
    num_stages: 2
  selection:
    pad_slot: 'cache_indices 中等于 pad_slot_id（默认 -1）的序列跳过'
  evidence:
  - src-conv1d-sglang-triton
- id: v-ssd-chunk-scan-sglang
  contract: contract-mamba-ssd-chunk-scan
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  language: triton
  backend: maca
  applicability:
    layout: 'C (batch, seqlen, ngroups, dstate)'
    requires: 'chunk_size 由上层保证为 2 的幂'
  selection:
    initial_states_with_seq_idx: 'batch==1 且 chunk_indices/chunk_offsets 必须提供'
  evidence:
  - src-ssd-scan
- id: v-ssd-chunk-state-sglang
  contract: contract-mamba-ssd-chunk-state
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  language: triton
  backend: maca
  applicability:
    states_dtype: float32
  selection:
    cumsum_dtype: 'dt_out 与 dA_cumsum 为 float32'
  evidence:
  - src-ssd-state
- id: v-ssd-bmm-sglang
  contract: contract-mamba-ssd-bmm
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py
  language: triton
  backend: maca
  applicability:
    supports_groups: true
    supports_seq_idx: true
  selection:
    dot_dtype: 'bf16 > fp16 > fp32 由输入 dtype 决定'
  evidence:
  - src-ssd-bmm
- id: v-ssd-state-passing-sglang
  contract: contract-mamba-ssd-state-passing
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py
  language: triton
  backend: maca
  applicability:
    final_states_dtype: float32
    cont_batched: '需要 seq_idx 与 chunk_offsets'
  selection:
    grid: '(cdiv(dim, BLOCK_SIZE), batch, nheads)'
  evidence:
  - src-ssd-passing
- id: v-mamba-ssm-sglang
  contract: contract-mamba-ssm-selective-scan
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py
  language: triton
  backend: maca
  applicability:
    pad_slot_id: -1
    stochastic_rounding: '仅 state.dtype == float16'
  selection:
    block_size_m: 'dstate<=16→32, <=32→16, <=64→8, <=128→8(num_warps=1), else→4(num_warps=8)'
    autotune: '禁用 autotune，改为手工表，避免覆盖 state'
  evidence:
  - src-mamba-ssm
- id: v-mamba-ssm-vllm-metax
  contract: contract-mamba-ssm-selective-scan
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  language: cuda
  backend: maca
  applicability:
    dtypes: 'input/state bf16/fp16/fp32 组合，weight=float32'
    max_dstate: 256
  selection:
    block_size: 'cache_enabled 且 block_size==1024 → kNItems=16；seqlen<=256→<64,4>；<=512→<64,8>；<=1024→<64,16>；else <128,16>'
    kDirectIO: 'kVarlen=false 且 seqlen 为 kNThreads*kNItems 整数倍且 kNLoads==1'
  evidence:
  - src-vllm-selective
  - src-vllm-scan-h
claims:
- id: causal-conv1d-contract
  kind: code
  section: causal_conv1d：布局、状态与 pad slot 合同
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-conv1d-mcoplib
  - src-conv1d-sglang-jit
  - src-conv1d-sglang-triton
  locator: mcoplib/mcoplib/triton_causal_conv1d_fwd.py:820-916
  note: channel-last、weight (dim,width)、conv_states (...,dim,width-1)、query_start_loc (batch+1)、pad_slot_id=-1 跳过、silu/swish；mcoplib 验证 weight.shape==(dim,4) 且 conv_states.shape[2]>=3；C500 按 max_seq_len 和 dim==24576 分三档 BLOCK_M/BLOCK_N/num_warps。
- id: ssd-five-step-pipeline
  kind: code
  section: Mamba2 SSD 五步流水与数值契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-ssd-combined
  - src-ssd-state
  - src-ssd-bmm
  locator: sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:55-190
  note: chunk_size 必须为 2 的整数次幂；五步依次为 chunk cumsum、chunk_state(states_in_fp32=True)、state_passing(带 initial_states/seq_idx/chunk_offsets)、bmm(CB 输出 float32)、chunk_scan；形状断言含 nheads%ngroups==0 与 states (batch,nchunks,nheads,headdim,dstate)。
- id: ssd-chunk-scan-contract
  kind: code
  section: ssd_chunk_scan：因果掩码、D 残差与 z 门
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-ssd-scan
  locator: sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:470-700
  note: cb 按 exp(dA_cs_m-dA_cs_k) 与 dt_k 缩放并加因果掩码 offs_m>=k+offs_k，D 可选残差，z 分支 out_x 与 out 分别写并用 z*sigmoid(z) 门控；有 seq_idx 与 initial_states 时强制 batch==1 且需要 chunk_indices/chunk_offsets；BLOCK_SIZE_DSTATE=max(next_pow2(dstate),16)。
- id: ssd-chunk-state-cumsum-contract
  kind: code
  section: ssd_chunk_state 与 chunk cumsum：softplus、clamp 与 FP32 状态
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-ssd-state
  locator: sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:37-755
  note: cumsum kernel 的 chunk pid 用 int64；dt+bias 后 dt<=20 做 softplus，clamp 到 dt_limit，越界 dt 置 0，dA=dt*A 并做 chunk 内 cumsum，输出 dt_out 与 dA_cumsum 为 float32；_chunk_state_fwd 默认 states_in_fp32=True 且输出 (batch,nchunks,nheads,headdim,dstate)。
- id: ssd-bmm-and-state-passing
  kind: code
  section: ssd_bmm 与 ssd_state_passing：序列边界与连续批处理
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-ssd-bmm
  - src-ssd-passing
  locator: sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:195-281
  note: bmm 的 seq_idx 会清零跨序列元素且 causal=True 只保证 i<=j；dot_dtype 按输入 dtype 选 bf16/fp16/fp32。state_passing 在连续批处理下强制要求 seq_idx 与 chunk_offsets，常规 initial_states 形状 (batch,nheads,dim)，final_states 恒为 float32，输出网格 (cdiv(dim,BLOCK), batch, nheads)。
- id: mamba-ssm-update-contract
  kind: code
  section: mamba_ssm：解码 selective scan、softplus 与随机舍入
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mamba-ssm
  - src-vllm-selective
  - src-vllm-scan-h
  locator: sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:400-518
  note: SGLang mamba_ssm 要求 state (batch,nheads,dim,dstate)、x/dt (batch,T,nheads,dim)、A (nheads,dim,dstate)、B/C (batch,T,ngroups,dstate)、D (nheads,dim)；PAD_SLOT_ID=-1，手调 BLOCK_SIZE_M/num_warps 表，tie_hdim 检测 stride 为 0，随机舍入要求 state.float16；vLLM-metax selective_scan_fwd 用 float2 扫描、delta<=20 softplus、A*=log2e 后 exp2f，final_states=float32，MAX_DSTATE=256。
gaps:
- 本卡未记录任何上机数值误差、吞吐或回归测试结果；contracts/variants 里的常数与形状均来自源码断言和模板参数，未经独立硬件验证。
- SGLang JIT causal_conv1d 的底层 CUDA 文件 mamba/causal_conv1d.cuh 不在固定 sglang 快照引用的 Python 路径内，内部实现细节不可核验。
- mcoplib 的 triton_causal_conv1d_fwd 优化路径只验证 width==4；其他宽度行为只由 SGLang 通用 Triton 路径声明。
- vLLM-metax selective_scan.h 的包含片段涉及非 MACA 平台宏分支；本卡只引用其参数结构与扫描算子定义，不推断其他平台分支的可编译性。
---

## causal_conv1d：布局、状态与 pad slot 合同

### 输入与输出布局

所有 MACA 侧 causal_conv1d 实现都把特征维放在最内层（channel-last）：

- mcoplib Triton：`x` 为 `(dim, cu_seqlen)`，y 写入新分配的 `out`；`query_start_loc` 为 `(batch+1)` 的累积长度；权重 `(dim, 4)`；`conv_states` 为 `[num_cache_lines, dim, >=3]`，并支持 `cache_indices` 连续批处理映射（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:23-62`；`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:820-848`）。
- SGLang JIT：`causal_conv1d_fwd` 与 `causal_conv1d_update` 是 in-place custom op，修改 `x` 与 `conv_states`（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:1-5`；`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:51-106`）。支持 dtype 为 fp16/bf16/fp32；数学模式仅在 `(9,0)` 架构使用 `fast_math`，其他为 `precise_math`，以保持 SiLU 尾部位模式一致（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:25-48`）。
- SGLang Triton：`causal_conv1d_fn` 文档规定 `x` `(dim, cu_seq_len)`、`weight` `(dim, width)`、`conv_states` `(..., dim, width-1)`、`query_start_loc` `(batch+1)`、`bias` `(dim,)`、`activation` 为 None/`silu`/`swish`/True、`pad_slot_id` 默认 `-1`（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:408-466`）。

### 状态更新与 pad slot

- **状态长度**：`state_len = width - 1`，`np2_statelen = next_power_of_2(state_len)`（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:472-476`）。`conv_states` 末维允许大于 `width-1`，kernel 内以 `width-1 <= conv_states.shape[2]` 校验（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:487-502`）。
- **pad slot**：`mcoplib` 中 `PAD_SLOT_ID = -1`；若 `idx_seq == pad_slot_id` 直接 return，且连续批处理取出的 `conv_state_batch_coord == pad_slot_id` 时也直接 return（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:8-8`；`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:83-111`）。SGLang Triton 同样定义 `PAD_SLOT_ID = -1` 并在文档中说明 `cache_indices=[pad_slot_id, 1, 20, pad_slot_id]` 时下标 0 与 3 不处理（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:15-15`；`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:449-463`）。
- **初始状态与偏移**：`has_initial_state` 标记每个序列是否用 `conv_states[cache_indices[i]]` 作为初始状态，随后该 cache line 左移并写入新 token（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:429-455`）。
- **in-place 语义**：SGLang JIT 的 `mamba_causal_conv1d_fwd` 声明 `mutates_args=["x", "conv_states"]`，`mamba_causal_conv1d_update` 声明 `mutates_args=["x", "conv_state"]`（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:51-54`；`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:81-84`）。

### 核函数分块与 C500 形状策略

mcoplib 把 C500 策略与其他代际显式分开（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:850-876`）：

| 条件 | BLOCK_M | BLOCK_N | num_warps |
| --- | --- | --- | --- |
| xcore1000/1008 且 `max_seq_len <= 32` | 8 | 256 | 4 |
| xcore1000/1008 且 `dim == 24576` 且 `max_seq_len <= 64` | 16 | 256 | 2 |
| xcore1000/1008 其他（长 prefill） | 32 | 512 | 4 |
| 非 xcore1000/1008 | 32 | 512 | 2 |

网格为 `(len(seq_lens_cpu), cdiv(max_seq_len, BLOCK_M), cdiv(dim, BLOCK_N))`，`num_stages=2`（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:878-915`）。SGLang Triton 的网格为 `(batch, ceil(max_seq/BLOCK_M), ceil(dim/BLOCK_N))`，`BLOCK_M=8`、`BLOCK_N=256`、`num_stages=2`（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:533-587`）。

## Mamba2 SSD 五步流水与数值契约

`ssd_combined.py` 把 chunked prefill 分解成 5 个子阶段（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:116-190`）：

1. **chunk cumsum**：`_chunk_cumsum_fwd(dt, A, chunk_size, dt_bias=..., dt_softplus=..., dt_limit=...)` 返回 `dA_cumsum` 与处理后的 `dt`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:125-129`）。
2. **chunk_state**：`_chunk_state_fwd(B, x, dt, dA_cumsum, seq_idx=seq_idx, states_in_fp32=True)` 计算每个 chunk 的局部状态（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:131-133`）。
3. **state_passing**：对重排为 `(..., p n)` 的状态执行 `_state_passing_fwd`，传入 `dA_cumsum`、可选 `initial_states`、`seq_idx`、`chunk_size`、`out_dtype`、`is_cont_batched=cu_seqlens is not None` 与 `chunk_offsets`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:135-162`）。
4. **bmm**：`CB = _bmm_chunk_fwd(C, B, chunk_size, seq_idx=seq_idx, output_dtype=torch.float32)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:164-165`）。
5. **chunk_scan**：把 CB、x、dt、dA_cumsum、C、states、D、z、seq_idx、initial_states 交给 `_chunk_scan_fwd`，得到每 chunk 输出（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:167-190`）。

管线入口的契约断言（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:77-114`）：

- `chunk_size` 必须是整型 2 的幂（`is_int_pow_2`）。
- `x`: `(batch, seqlen, nheads, headdim)`，`B`: `(batch, seqlen, ngroups, dstate)`，且 `nheads % ngroups == 0`；`C.shape == B.shape`。
- `dt`: `(batch, seqlen, nheads)`；`A`: `(nheads,)`。
- `z` 若存在形状必须等于 `x`；`D` 为 `(nheads, headdim)` 或 `(nheads,)`。
- `seq_idx` 为 `(batch, seqlen)`；末维或 seqlen 维至少有一个连续，否则调用 `.contiguous()`。
- `initial_states` 在 `cu_seqlens is None` 时为 `(batch, nheads, headdim, dstate)`，否则为 `(len(cu_seqlens)-1, nheads, headdim, dstate)`。

连续批处理边界：当提供 `initial_states`、`seq_idx`、`is_cont_batched` 与 `chunk_offsets` 时，`state_passing` 在检测到 `seq_idx` 变化时停止前传状态并切换到对应 `initial_states`；`dA_cumsum` 必须从序列起点开始计算（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_combined.py:135-159`）。

## ssd_chunk_scan：因果掩码、D 残差与 z 门

`_chunk_scan_fwd` 的形状契约（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:575-604`）：

- `x`: `(batch, seqlen, nheads, headdim)`；由 `dt.shape` 取 `nchunks, chunk_size`。
- `C`: `(batch, seqlen, ngroups, dstate)` 且 `nheads % ngroups == 0`。
- `cb`: `(batch, nchunks, ngroups, chunk_size, chunk_size)`。
- `dt` 与 `dA_cumsum`: `(batch, nheads, nchunks, chunk_size)`。
- `states`: `(batch, nchunks, nheads, headdim, dstate)`。
- `D`: `(nheads, headdim)` 或 `(nheads,)`；`z` 若存在与 `x` 同形；`out` 与 `x` 同形。
- 当 `seq_idx` 与 `initial_states` 同时存在，强制 `batch == 1` 且 `chunk_indices`、`chunk_offsets` 必须已设置；若只有 `seq_idx` 而无 `initial_states`，两者被置空（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:589-602`）。
- 有 `z` 时额外分配 `out_x = torch.empty_like(x)`，并断言 `out_x.stride() == out.stride()`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:606-610`）。

内核计算（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:470-557`）：

- `cb *= exp(dA_cs_m - dA_cs_k)` 后乘 `dt_k`，再按 `IS_CAUSAL` 用 `offs_m >= k + offs_k` 做因果掩码并置零，然后转回 `x` 的 dtype 参与 `tl.dot(cb, x)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:470-493`）。
- `HAS_D` 分支按 `D_HAS_HDIM` 读取二维或一维 `D`，加上 `x_residual * D`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:498-511`）。
- `HAS_Z` 分支先把 `acc` 写入 `out_x`，再读取 `z` 计算 `acc *= z * tl.sigmoid(z)` 后写入 `out`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:513-557`）。

启动参数：网格为 `(cdiv(chunk_size, BLOCK_SIZE_M) * cdiv(headdim, BLOCK_SIZE_N), batch*nchunks 或 len(chunk_offsets), nheads)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:612-617`），`BLOCK_SIZE_DSTATE = max(next_power_of_2(dstate), 16)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:694-699`）。

## ssd_chunk_state 与 chunk cumsum：softplus、clamp 与 FP32 状态

`_chunk_cumsum_fwd_kernel` 的数值顺序（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:37-126`）：

1. `pid_c` 转为 `tl.int64`，注释明确防止长序列索引溢出（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:73-76`）。
2. 读取 `dt` 转 fp32，若 `HAS_DT_BIAS` 则加 `dt_bias`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:95-104`）。
3. 若 `DT_SOFTPLUS`，`dt = tl.where(dt <= 20.0, softplus(dt), dt)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:105-106`）。
4. `dt = minimum(maximum(dt, dt_min), dt_max)`；越出 `chunk_size_limit` 的 `dt` 置 0（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:107-112`）。
5. `dt_out` 写回 fp32；`A` 转 fp32 后 `dA = dt * A`，沿 chunk 维 `tl.cumsum(dA, axis=1)` 并写入 `dA_cumsum`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:113-125`）。

主机侧契约（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:634-683`）：`dt` 为 `(batch, seqlen, nheads)`，`A` 为 `(nheads,)`，`dt_bias` 若存在为 `(nheads,)`；输出 `dt_out` 与 `dA_cumsum` 均为 `torch.float32`，形状 `(batch, nheads, nchunks, chunk_size)`，网格 `(batch, nchunks, cdiv(nheads, BLOCK_SIZE_H))`。

`_chunk_state_fwd`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:686-755`）：默认 `states_in_fp32=True`，状态形状 `(batch, nchunks, nheads, headdim, dstate)`、dtype 为 float32；校验 `B`/`dt`/`dA_cumsum` 形状及 `seq_idx`；网格 `(cdiv(headdim, BLOCK_SIZE_M) * cdiv(dstate, BLOCK_SIZE_N), batch*nchunks, nheads)`。另有 `chunk_state_varlen` 处理变长路径（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:758-836`）。

## ssd_bmm 与 ssd_state_passing：序列边界与连续批处理

### ssd_bmm

`_bmm_chunk_fwd(a, b, chunk_size, seq_idx=None, causal=False, output_dtype=None)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:193-240`）：

- `a` 为 `(batch, seqlen, k)` 或带 `ngroups` 的四维；`b.shape == a.shape`；`seq_idx` 为 `(batch, seqlen)`。
- `seq_idx[i] != seq_idx[j]` 的输出被清零（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:194-203`）。
- `causal=True` 时只保证 `i <= j` 正确，`i > j` 可为任意值（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:199-200`）。
- 输出形状为 `(batch, nchunks, chunk_size, chunk_size)` 或带 `ngroups` 维度；`out_dtype` 默认取 `a.dtype`。
- `dot_dtype` 由输入 dtype 决定：任一输入为 bf16 用 `tl.bfloat16`，否则任一为 fp16 用 `tl.float16`，否则 `tl.float32`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:229-237`）。

### ssd_state_passing

`_state_passing_fwd`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:195-281`）：

- 输入 `states`: `(batch, nchunks, nheads, dim)`；`dA_cumsum`: `(batch, nheads, nchunks, chunk_size)`，且 `chunk_size` 若提供必须等于 `dA_cumsum.shape[-1]`。
- 连续批处理（`is_cont_batched=True`）且提供 `initial_states` 时，强制要求 `seq_idx` 与 `chunk_offsets` 同时存在（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:204-217`）。
- 常规批处理下 `initial_states.shape == (batch, nheads, dim)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:218-221`）。
- 输出 `out` 形状 `(batch, nchunks, nheads, dim)`，dtype 由 `states.dtype` 或 `out_dtype` 决定；`final_states` 形状 `(batch, nheads, dim)` 且 dtype 恒为 `torch.float32`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:226-232`）。
- 网格 `(cdiv(dim, BLOCK_SIZE), batch, nheads)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:233-280`）。
- kernel 内以 fp32 初始化/读取 `initial_states`，按 chunk 写回 out，并在 `seq_idx` 边界切换序列状态（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:97-115`）。

## mamba_ssm：解码 selective scan、softplus 与随机舍入

### SGLang Triton 路径

`mamba_ssm.py` 定义 `PAD_SLOT_ID = -1`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:16-16`），softplus 按 Triton 版本分支：Triton3 用 `log(exp(dt)+1)`，其他用 `log1p(exp(dt))`，阈值均为 `dt <= 20.0`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:18-32`）。

- **随机舍入**：`convert_rs_fp16x2` 通过 inline asm `cvt.rs.f16x2.f32` 实现；启用 `enable_stochastic_rounding` 时要求 `state.dtype == torch.float16`，否则 `ValueError`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:35-47`；`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:401-407`）。
- **形状契约**：`state` 3D 时 `unsqueeze(1)`；`x`/`dt` 2D/3D 时补维到 `(batch, T, nheads, dim)`；`A` 2D 时 `unsqueeze(0)`；`B`/`C` 2D/3D 补到 `(batch, T, ngroups, dstate)`；`D`/`dt_bias` 补到 `(nheads, dim)`；最终断言 `A.shape == (nheads, dim, dstate)`、`nheads % ngroups == 0`、`out.shape == x.shape`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:409-461`）。
- **网格与分块**：网格 `(cdiv(dim, BLOCK_SIZE_M), batch, nheads)`；禁用手工表以外的 autotune（注释说明 autotune 会覆盖 state），分块表为 `dstate<=16 → (32,4)`、`<=32 → (16,4)`、`<=64 → (8,4)`、`<=128 → (8,1)`、否则 `(4,8)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:463-479`）。
- **tie_hdim 与 PDL**：`tie_hdim` 检查 `A` 与 `dt`/`dt_bias` 末两维 stride 是否为 0；`is_arch_support_pdl()` 为真时传 `USE_GDC=True, launch_pdl=True`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/mamba_ssm.py:480-498`）。

### vLLM-metax C++ selective_scan

`selective_scan_fwd.cu` 的 traits（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:19-66`）：

- `static_assert(kNItems % 4 == 0)`；输入/权重/状态类型分别为 `input_t`、`weight_t`、`state_t`，`kNBytes` 2 或 4；`scan_t = float2`。
- `kMinBlocks = kNThreads < 128 ? 5 : 3`（注释：128 线程时 MinBlocksPerMP=3 比 2 提升 occupancy）。
- `kDirectIO = kVarlen_ ? false : kIsEvenLen && kNLoads == 1`；`kIsEvenLen` 在 `kVarlen_` 时强制 false（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:37-44`）。

kernel 关键数值路径（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:162-320`）：

- chunk 大小：`block_size = params.cache_enabled ? params.block_size : 2048`；APC 模式下从 `cu_chunk_seqlen` 与 `last_chunk_indices` 推导首尾 chunk 与偏移（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:162-202`）。
- `delta_vals = float(delta_load) + delta_bias`；`delta_softplus` 时 `<= 20.f` 用 `log1pf(expf(x))`；`delta_u_vals = delta * u`；`out_vals = D * u`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:226-238`）。
- `A_val[r] *= M_LOG2E`，注释明确“乘以 log2e 以便用 `exp2f` 代替 `expf`”；随后 `thread_data[i] = make_float2(exp2f(delta_vals * A_val), ...)`，并把越界 token 置为 `(1.f, 0.f)`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:242-295`）。
- 扫描算子 `SSMScanOp<float>::operator()` 定义为 `(ab1.x * ab0.x, ab1.x * ab0.y + ab1.y)`，即先乘衰减再累加输入；`SSMScanPrefixCallbackOp` 维护跨 chunk 的 running prefix（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:191-214`）。
- `SSMParamsBase` 携带 `batch/dim/seqlen/dstate/n_groups/dim_ngroups_ratio`、`delta_softplus`、`cache_enabled`、`block_size`、所有 stride 与 `query_start_loc`/`cache_indices`/`has_initial_state`/`block_idx_first_scheduled_token`/`block_idx_last_scheduled_token`/`initial_state_idx`/`cu_chunk_seqlen`/`last_chunk_indices` 指针；`MAX_DSTATE = 256`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:20-80`；`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:110-110`）。

launch 分派（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:393-444`）：

- `kNRows = 1`；`kIsVariableB = kIsVariableC = true`（为缩减二进制体积）。
- `kIsEvenLen = seqlen % (kNThreads * kNItems) == 0`；网格为 `(batch, dim / kNRows)`；`kSmemSize >= 48 * 1024` 时设置 `cudaFuncAttributeMaxDynamicSharedMemorySize`。
- 分派表：`cache_enabled && block_size == 1024 → <64,16>`；`seqlen <= 256 → <64,4>`；`<= 512 → <64,8>`；`<= 1024 → <64,16>`；否则 `<128,16>`。
- 显式实例化输入/权重/状态组合包括 bf16/fp16/fp32 的常见搭配，其中 weight 固定为 float。

## 未决条件

- SGLang JIT causal_conv1d 的底层 CUDA 源文件 `mamba/causal_conv1d.cuh` 不在固定快照中，其寄存器/共享内存与 warp 结构无法核验；本卡只记录 Python 侧 custom op 契约与 dtype/math_mode 选择。
- mcoplib `triton_causal_conv1d_fwd.py` 的优化 kernel 只覆盖 `width == 4`（验证断言 `weight.shape == (dim, 4)`），其他 width 是否仍有可用路径未在该文件得到证明。
- 本卡未做数值误差对比或硬件实测；contracts 中的 float32 中间态、softplus 阈值与 clamp 范围都来自源码断言，不能替代针对具体模型的精度回归。
- SSD 的 `chunk_state_varlen` 与 `mamba_ssm` 的 `intermediate_states_buffer`/EAGLE 树路径仅按签名与局部片段记录，其完整行为需结合各自调用方继续核对。
- 关联阅读：`../optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels.md`、`../operators/linear-attention.md`、`../operators/activation.md`。
