---
type: Operator
title: solve_tril 与 KDA/GDN chunk 递推算子契约：前向代入、块合并、门控 cumsum 与数值累积边界
description: 覆盖 mcoplib/SGLang/vLLM-metax 中 solve_tril 与 KDA/GDN chunk 递推的源码级契约：对角块前向代入、块合并求 (I+A)^-1、融合 kkt+solve_tril、gate softplus 与 chunk cumsum、chunk delta h 状态布局、sub-chunk 并行与 decay 拆分、fused recurrent forward/update，以及 chunk_size/BC 约束与精度边界。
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
- key: src-kda-inter-solve
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py#L54-L892
  locator: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  role: implementation
- key: src-kda-py
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L1-L523
  locator: mcoplib/triton_kda.py
  role: implementation
- key: src-kda-recurrent
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_recurrent_gated_delta_rule.py#L14-L315
  locator: mcoplib/triton_fused_recurrent_gated_delta_rule.py
  role: implementation
- key: src-chunk-delta-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L1-L920
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: src-kda-intra-token-parallel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_intra_token_parallel.py#L1-L164
  locator: mcoplib/triton_sglang_chunk_intra_token_parallel.py
  role: implementation
- key: src-native-chunk-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1-L51
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: src-sglang-chunk-fwd
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/chunk_fwd.py#L40-L405
  locator: python/sglang/kernels/ops/attention/fla/chunk_fwd.py
  role: implementation
- key: src-sglang-chunk-intra
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/chunk_intra.py#L25-L1043
  locator: python/sglang/kernels/ops/attention/fla/chunk_intra.py
  role: implementation
- key: src-vllm-chunk-delta-h
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L7-L55
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: constraint
- key: src-vllm-kda
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/kda.py#L4-L85
  locator: vllm_metax/patch/bugfix/triton_support/kda.py
  role: constraint
- key: src-vllm-glm5-kda
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/metax/ops/third_party/kda/kernels.py#L18-L940
  locator: vllm_metax/models/glm5next/metax/ops/third_party/kda/kernels.py
  role: example
aliases:
- solve_tril kda recurrence
- chunked gated delta rule solve tril
- kda chunk cumsum gate contract
- tril inverse block merge
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: contract-chunk-solve-tril
  operator: chunk_solve_tril
  match:
    A: '严格下三角/对角块矩阵，由 beta * K @ K^T 缩放得到；对角块经前向代入求 (I + A_diag)^-1'
    BC: '对角子块大小，默认 16，需为 2 的幂且 BC>=16'
    BT: 'chunk/输出 A 的末维，默认 64，需满足 BC 整除 BT'
    output: 'Akk / A 形状 [B,T,H,BT]（或 varlen 等价的 packed 布局）'
  pending: []
  boundary: '融合 kkt+solve_tril 路径把 1+2 两个 kernel 合并，避免中间 A 的 HBM 往返；mcoplib inter_solve 路径要求 token_parallel 已先写出对角 Akkd(fp32)，safe_gate 对角 kernel 的预求逆与原始对角块在 USE_SAFE_GATE/FUSE_DIAGONAL 组合下分支不同。'
  semantics: '前向代入：从第 2 行起按 b_a = -row + b_a @ b_Ai 迭代更新对角块逆，随后加单位阵；块合并：用六个下三角块公式 b_Ai_ij = -Ai_ii @ A_ij @ Ai_jj（跨两个子块的项用两次 tl.dot 组合）得到完整 (I+A)^-1。'
  fields:
    SOLVE_TRIL_DOT_PRECISION: 'mcoplib 按 is_tf32_supported 取 tf32/ieee；MACA 目标该布尔为假，实际为 ieee；SGLang chunk_intra.py 硬编码 ieee'
    safe_gate: 'USE_SAFE_GATE=True 且 FUSE_DIAGONAL=False 时对角块由 safe_gate 对角 kernel 预求逆；否则在 inter_solve 内做前向代入'
  variants:
  - v-solve-tril-mcoplib-inter-solve
  - v-solve-tril-sglang-kkt-solve
  - v-solve-tril-vllm-glm5-call
  evidence:
  - src-kda-inter-solve
  - src-sglang-chunk-fwd
  - src-sglang-chunk-intra
  - src-vllm-glm5-kda
- id: contract-kda-chunk-gate-cumsum
  operator: kda_chunk_gate_cumsum
  match:
    g: '[B, T, H, S] 四维门控输入'
    A_log: '每头/通道的 A 参数'
    dt_bias: 'optional，与 A_log 匹配'
    chunk_size: '正整数且必须是 2 的幂'
    cu_seqlens: 'optional，varlen 时要求 B==1'
  pending: []
  boundary: 'mcoplib kda_gate_chunk_cumsum 仅在 MACA xcore1000/xcore1008 且 (S,BT)==(128,64) 时按 H/T 选择固定 C500 配置；否则走默认搜索空间。vLLM-metax 的 kda_gate_fwd_kernel 限制 num_warps 为 [2,4,8,16]（上游 32-warp 不受支持）。'
  semantics: '在 chunk 内融合 KDA gate 激活与 local cumsum；softplus 在 g_scaled > threshold 时走线性分支，否则 (1/beta)*log(1+exp(g_scaled))；USE_LOWER_BOUND 时用 lower_bound*sigmoid(b_a*b_g)；输出 y=-b_a*sp。'
  fields:
    softplus_threshold: '20.0（_softplus_fwd 用 x<20 分支）；vLLM kda 用 threshold 参数'
    output_dtype: 'mcoplib 默认 torch.float'
  variants:
  - v-kda-gate-cumsum-mcoplib
  - v-kda-gate-vllm
  evidence:
  - src-kda-py
  - src-vllm-kda
- id: contract-kda-chunk-recurrence
  operator: kda_chunk_recurrence
  match:
    k_q_v_w_u: '[B,T,H,K] / [B,T,H,V] 系列 packed 或 dense 张量'
    gk: 'chunk-local 门控 cumsum，按通道或按头维'
    h0_ht: '循环状态 [N,HV,V,K]，初始/最终按需'
    cu_seqlens: 'optional，varlen 与 continuous batching 的序列边界'
  pending: []
  boundary: 'chunk_delta_h 的 C500 与 C600-U 行为在 packed H=12/T=8192 家族相反：C500 用 fused K=128 BV=32 路径，C600-U 回退 generic BV=64；full-chunk 无尾块时走 tailfree（去掉 boundary_check 并保持状态转置 [64,BV]）。'
  semantics: '按 chunk 维护 fp32 状态 b_h，逐 chunk 以 exp(g) / exp2(g) 衰减，w·h 与 k·v 更新，写出 chunk 起始状态与新值；intra 子块并行计算 Aqk/Akk 对角贡献，inter_solve 计算跨子块 Akk 并求解逆。'
  fields:
    CHUNK_SIZE: '64（triton_sglang_chunk_delta_h.py 与 native CUDA 路径）'
    state_dtype: '循环累加 fp32，最终可存储 bf16/bf16-state 或 fp32'
  variants:
  - v-kda-chunk-h-mcoplib
  - v-kda-chunk-h-vllm
  - v-kda-chunk-h-native-cu
  - v-kda-inter-solve-mcoplib
  evidence:
  - src-chunk-delta-h
  - src-vllm-chunk-delta-h
  - src-native-chunk-h
  - src-sglang-chunk-intra
- id: contract-kda-chunk-intra-subchunk
  operator: kda_chunk_intra_subchunk
  match:
    q_k_gk: '[B,T,H,K]；gk 为 chunk-local 门控 cumsum（fp32）'
    beta: '[B,T,H]'
    Aqk: '[B,T,H,BT]；Akk: [B,T,H,BC]'
    BC: '>=16 的 2 的幂且整除 BT'
  pending: []
  boundary: 'sub-chunk 并行版本每个 program 只读一次 q/k/g/beta 行，替代 token-parallel 约 8.5x 的 k/g 重读；decay 拆分 2^(g_i-g0) * 2^(-(g_j-g0)) 在 BC=16 子块内 g_i-g0<=0，但大负差会使倒数因子溢出，仍需数值范围验证。'
  semantics: '在 BC 子块内计算 Aqk[i,j]=scale*<q_i*2^(g_i-g0), k_j*2^(-(g_j-g0))>（j<=i）与 Akk[i,j]=<beta_i*k_i*2^(g_i-g0), k_j*2^(-(g_j-g0))>（j<i）；以 [2*BC,K]x[K,BC] 堆叠 dot 一次完成两块（allow_tf32=False），按三角掩码写 Aqk/Akk。'
  fields:
    stacked_dot: '[2*BC, K] x [K, BC]，避免两次半占用的 MMA'
    precision: 'allow_tf32=False，保持 FP32 Akk 误差边界'
  variants:
  - v-kda-intra-token-parallel
  - v-kda-intra-sglang
  evidence:
  - src-kda-intra-token-parallel
  - src-sglang-chunk-intra
  - src-kda-inter-solve
- id: contract-gated-delta-rule-recurrent-fused
  operator: gated_delta_rule_recurrent_fused
  match:
    q_k_v: 'dense 或 varlen 的 [B,T,H,K]/[B,T,H,V]'
    g_beta: 'g 按头或按通道；beta 可为 headwise 向量或标量'
    h0_ht: '[N,HV,V,K]（final_state 为 fp32）'
  pending: []
  boundary: 'input_guard 拒绝非连续张量且绝不复制 state pool；packed decode 允许 stride 感知的 state pool 与 state_idx<0 的零输出；张量必须位于同一 GPU。'
  semantics: '递归更新：对每步先衰减 b_h（exp(g) 或按通道 exp(gk)），以 (v - h·k) 经 beta 缩放后更新 h += beta*v_new⊗k，输出 o = h·q；可选内核内 qk L2 norm（eps 1e-6）。'
  fields:
    BK: 'next_power_of_2(K)'
    BV: 'min(next_power_of_2(V), 32)'
    num_stages: '3；num_warps=1'
  variants:
  - v-gdn-recurrent-mcoplib
  evidence:
  - src-kda-recurrent
  - src-kda-py
variants:
- id: v-solve-tril-mcoplib-inter-solve
  contract: contract-chunk-solve-tril
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    blocks: 'BT=4*BC，BC=16 默认'
  selection:
    c500: 'xcore1000/1008 单配置 BK=32, BV=64, num_warps=2, num_stages=4'
  evidence:
  - src-kda-inter-solve
- id: v-solve-tril-sglang-kkt-solve
  contract: contract-chunk-solve-tril
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/attention/fla/chunk_fwd.py
  language: triton
  backend: maca
  applicability:
    blocks: 'BT=chunk_size 默认 64，BC=16'
    output: 'A [B,T,H,BT]，k.dtype'
  selection:
    fusion: 'kkt+solve_tril 合并，3 kernel 降为 2 kernel'
  evidence:
  - src-sglang-chunk-fwd
- id: v-solve-tril-vllm-glm5-call
  contract: contract-chunk-solve-tril
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/models/glm5next/metax/ops/third_party/kda/kernels.py
  language: python
  backend: maca
  applicability:
    caller: 'GLM5-next KDA 路径'
  selection:
    output_dtype: 'k.dtype'
  evidence:
  - src-vllm-glm5-kda
- id: v-kda-gate-cumsum-mcoplib
  contract: contract-kda-chunk-gate-cumsum
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_kda.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    g_shape: '[B,T,H,S]'
  selection:
    c500: 'xcore1000/1008 且 (S,BT)=(128,64) 走固定配置；_GATE_BLOCK_SIZES=(16,32)'
    non_c500: '_GATE_BLOCK_SIZES=(32,64)'
  evidence:
  - src-kda-py
- id: v-kda-gate-vllm
  contract: contract-kda-chunk-gate-cumsum
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/patch/bugfix/triton_support/kda.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    num_warps: '[2,4,8,16]'
    BT: '[32,64,128]'
    num_stages: '[2,3]'
  evidence:
  - src-vllm-kda
- id: v-kda-chunk-h-mcoplib
  contract: contract-kda-chunk-recurrence
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_sglang_chunk_delta_h.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    CHUNK_SIZE: 64
  selection:
    c500_packed_h12: 'N=4,H=Hg=12,T=8192 且条件全满足时 BV=32 fused；C600-U 回退 generic BV=64'
    tail_free: '所有序列长度整除 chunk_size 时去掉 boundary_check 并保持状态 [64,BV]'
  evidence:
  - src-chunk-delta-h
- id: v-kda-chunk-h-vllm
  contract: contract-kda-chunk-recurrence
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    affected_upstream: 'vLLM 0.32.0 (5df63a7203cd)'
  selection:
    num_stages: '[1]'
    BV: '[32,64]'
    num_warps: '[2,4]'
  evidence:
  - src-vllm-chunk-delta-h
- id: v-kda-chunk-h-native-cu
  contract: contract-kda-chunk-recurrence
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/chunk_gated_delta_rule_fwd_h_native.cu
  language: cuda
  backend: maca
  applicability:
    K: 128
    V: 128
    BT: 64
    default_Bv: 64
  selection:
    c500: '__MACA_ARCH__==1000 || 1008；Pool=true 形式覆盖 pooled/sentinel 契约'
  evidence:
  - src-native-chunk-h
- id: v-kda-inter-solve-mcoplib
  contract: contract-kda-chunk-recurrence
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
  selection:
    fuse_recompute: 'True 时直接产出 w/u/kg，否则写 Akk_inv'
    safe_gate: '决定对角块是否预求逆'
  evidence:
  - src-kda-inter-solve
- id: v-kda-intra-token-parallel
  contract: contract-kda-chunk-intra-subchunk
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_sglang_chunk_intra_token_parallel.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    BC: '>=16 的 2 的幂且整除 BT'
  selection:
    layout: '每个 program 拥有 <=BC token 的对角子块，读一次 q/k/g/beta'
    num_warps: 4
  evidence:
  - src-kda-intra-token-parallel
- id: v-kda-intra-sglang
  contract: contract-kda-chunk-intra-subchunk
  repository: MetaX-MACA/sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/attention/fla/chunk_intra.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    BT: 64
    BC: 16
  selection:
    safe_gate: '真走 intra_sub_chunk；假走 token_parallel'
  evidence:
  - src-sglang-chunk-intra
- id: v-gdn-recurrent-mcoplib
  contract: contract-gated-delta-rule-recurrent-fused
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_fused_recurrent_gated_delta_rule.py
  language: triton
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    NK: 1
  selection:
    BK: 'next_power_of_2(K)'
    BV: 'min(next_power_of_2(V), 32)'
    num_stages: 3
    num_warps: 1
  evidence:
  - src-kda-recurrent
claims:
- id: solve-tril-substitution-and-merge
  kind: code
  section: solve_tril：前向代入、块合并与数值精度
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-kda-inter-solve
  - src-sglang-chunk-fwd
  - src-sglang-chunk-intra
  locator: mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:568-650
  note: inter_solve 在前向代入时把对角块按 m_A=o_i>o_j 取负，从第 2 行循环 b_a = -row + sum(b_a[:,None]*b_Ai,0)，再补 m_I；块合并用 b_Ai_ij=-tl.dot(tl.dot(Ai_ii,A_ij,precision),Ai_jj,precision) 并组合跨两块项；SOLVE_TRIL_DOT_PRECISION 仅在 is_tf32_supported 为真时取 tf32 否则 ieee。
- id: kda-gate-cumsum
  kind: code
  section: KDA 门控 cumsum：chunk 约束与低 shared 搜索空间
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-kda-py
  - src-vllm-kda
  locator: mcoplib/mcoplib/triton_kda.py:461-523
  note: kda_gate_chunk_cumsum 要求 g 四维 [B,T,H,S]、varlen 时 B==1、chunk_size 为 2 的幂；_softplus_fwd 为 where(x<20, log(1+exp(x)), x)；C500 的 _GATE_BLOCK_SIZES=(16,32) 且按 H/T 固定 BS/num_warps；vLLM kda 补丁把 num_warps 限为 [2,4,8,16]，支持 lower_bound sigmoid 分支与 threshold 线性分支。
- id: chunk-recurrence-layout
  kind: code
  section: KDA/GDN chunk 递推：状态布局、decay 与 sub-chunk 并行
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-chunk-delta-h
  - src-vllm-chunk-delta-h
  - src-native-chunk-h
  - src-sglang-chunk-intra
  - src-vllm-glm5-kda
  locator: mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:3-22
  note: chunk_delta_h 固定 CHUNK_SIZE=64，C500 packed N=4/H=Hg=12/T=8192 走 fused K=128 BV=32，C600-U 回退 generic BV=64；full-chunk 无尾块时 tailfree 去掉 boundary_check 保持状态 [64,BV]；vLLM 补丁把 num_stages 限为 [1]、BV [32,64]；native CUDA 覆盖 K=V=128/BT=64 与 C500 __MACA_ARCH__ 1000/1008；SGLang chunk_kda_fwd_intra 默认 BT=64/BC=16 并在 fuse_recompute 路径写出 w/u/kg。
- id: numerical-stability
  kind: code
  section: 数值稳定与累积契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-kda-intra-token-parallel
  - src-kda-inter-solve
  - src-kda-recurrent
  - src-kda-py
  locator: mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:1-17
  note: sub-chunk 并行把 2^(g_i-g_j) 精确拆为 2^(g_i-g0)*2^(-(g_j-g0))，BC=16 内 g_i-g0<=0，但大负差可使 1/2^(g_j-g0) 溢出，源码明确要求数值范围验证；堆叠 dot 固定 allow_tf32=False；recurrent 状态与输出累加用 fp32，L2 norm eps=1e-6，decay 用 exp 或按通道 exp；softplus 阈值在 mcoplib 为 20、在 vLLM kda 为 threshold 参数。
- id: variant-dispatch
  kind: config
  section: 变体分派与平台边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-kda-inter-solve
  - src-kda-py
  - src-kda-recurrent
  - src-chunk-delta-h
  - src-sglang-chunk-fwd
  locator: mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:132-143
  note: xcore1000/xcore1008 判定为 backend==maca 且 arch==80；inter_solve 在该条件只用单配置 BK=32/BV=64/num_warps=2/num_stages=4 以绕过 autotune 基准；kda gate cumsum 在 C500 用 BS in (16,32) 搜索空间；recurrent 强制 NK==1 且 num_warps=1/num_stages=3；chunk_delta_h 按设备名 _is_metax_c500 区分 packed H=12 路径。
- id: gaps-and-boundaries
  kind: declaration
  section: 未决条件
  scope:
    platforms:
    - any
  evidence:
  - src-kda-inter-solve
  - src-kda-recurrent
  - src-chunk-delta-h
  locator: mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-916
  note: vLLM 补丁只针对 0.32.0（5df63a7203cd）的一处回归；native CUDA 是实验路径；SGLang chunk_intra 的 solve_tril 语义是否与 mcoplib inter_solve 完全一致仍需数值对比。
gaps:
- 本卡未做任何数值误差对比或上机测试；tf32/ieee 的选择、softplus 阈值与 decay 拆分都是源码级声明。
- SGLang 的 solve_tril 函数定义位于 vLLM 第三方 FLA solve_tril 模块（固定 sglang 快照只引用其调用），其实现细节需回查对应模块；本卡以 chunk_fwd/chunk_intra/inter_solve 的融合实现为证据。
- C550/C600-U 的 SOLVE_TRIL_DOT_PRECISION 实际运行时值依赖 is_tf32_supported（固定代码按 NVIDIA+capability>=8 计算，MACA 为假）；未来若改为按 MACA 能力判定，精度路径可能改变。
- mcoplib triton_sglang_chunk_delta_h 的 tailfree / fused 路径按设备名和形状硬编码，本卡未验证其他 N/H/T/dtype 组合的正确性。
---

## solve_tril：前向代入、块合并与数值精度

### 数学目标与两步法

solve_tril 的输入是严格下三角（或按 4 个 BC 子块划分的下三角块矩阵）`A`，输出 `(I + A)^{-1}`。在 chunked gated delta rule 中，矩阵来自 `beta * K @ K^T`，因此求解被拆成“对角子块前向代入 + 子块间块合并”：

1. **前向代入**：对每个 `[BC, BC]` 对角块，从第 2 行起迭代更新逆矩阵；`m_A = o_i > o_j` 取严格下三角为负，`m_I = o_i == o_j` 最后补单位阵（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:568-609`）。
2. **块合并**：相邻块用 `b_Ai10 = -tl.dot(tl.dot(b_Ai11, b_Akk10, precision), b_Ai00, precision)` 这类两次矩阵乘组合（`tl.dot` 嵌套），跨两块项在括号内先相加再乘外侧逆块（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:611-650`）。

### mcoplib inter_solve 的融合边界

`triton_chunk_kda_fwd_kernel_inter_solve_fused.py` 的 kernel 文档明确其职责（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:186-197`）：

- 输入前置条件：`token_parallel` 已经算出对角 Akk 块并写入 `Akkd`（fp32）。
- 本 kernel 依次：计算非对角 Aqk 写全局、非对角 Akk 留寄存器、从 `Akkd` 读 fp32 对角块、对对角块前向代入、合并出 `Akk_inv`、写回 `Akk`。
- 子块索引为 `i_tc0 = i_t*BT`、`i_tc1 = +BC`、`i_tc2 = +2*BC`、`i_tc3 = +3*BC`，即默认 `BT = 4*BC`（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:215-225`）。
- `safe_gate` 分支决定对角块是否已在外部预求逆：仅在 `USE_SAFE_GATE=True` 且 `FUSE_DIAGONAL=False` 时对角块是 pre-inverted；`FUSE_DIAGONAL=True` 或 `USE_SAFE_GATE=False` 时在 kernel 内执行前向代入（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:568-576`）。
- `FUSE_RECOMPUTE=True` 时不再写 `Akk_inv`，而是把 A 逆子块转回输入 dtype 并继续算 `w/u/kg`；否则按 `Akk` 的 10 个 `[BC, BC]` 块分别 store（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:652-660`；`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:852-892`）。

### 精度选择

`SOLVE_TRIL_DOT_PRECISION` 在 mcoplib 文件导入期决定：`is_tf32_supported` 为真时用 `tf32`，否则 `ieee`；而该布尔在固定源码中定义为“NVIDIA 且 compute capability >= 8”的条件，因此在 MACA 目标上实际落到 `ieee`（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:75-106`）。块合并的 `tl.dot` 均显式传 `input_precision=SOLVE_TRIL_DOT_PRECISION`（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:615-650`）。SGLang `chunk_intra.py` 则硬编码 `SOLVE_TRIL_DOT_PRECISION = tl.constexpr("ieee")`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:25-25`）。

### SGLang 的融合 kkt+solve_tril

`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py` 里的 `chunk_gated_delta_rule_fwd_kkt_solve_kernel` 直接融合 `chunk_scaled_dot_kkt_fwd` 与 `solve_tril`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:40-69`）：

- 在寄存器中一次算 10 个下三角 `[BC, BC]` 块（4 对角 + 6 非对角），应用 gate 与 beta 缩放（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:125-133`；`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:225-227`）。
- 前向代入用 `tl.sum(tl.where((o_i == i)[:, None], -b_A00, 0.0), 0)` 从寄存器行抽取，而不是从 HBM 读取（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:229-266`）。
- 块合并同样使用 `_MERGE_DOT_PRECISION`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:268-305`）。
- `chunk_gated_delta_rule_fwd_intra` 说明融合将 3 个 kernel launch 降到 2 个，并消除中间 `A` 的 HBM 往返；输出 `A` 为 `[B,T,H,BT]`，dtype 为 `k.dtype`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:341-405`）。

`chunk_intra.py` 则把 KDA 的 inter 子块与 solve_tril 融合并可选 recompute：`chunk_kda_fwd_intra` 默认 `BT=64`、`BC=16`，先由对角 kernel 写 `Akkd`（fp32），再调 `chunk_kda_fwd_kernel_inter_solve_fused`；`fuse_recompute=True` 时返回 `w,u,None,kg,Aqk,None`，非融合路径返回 `Akk` 并再调 separate recompute（`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:915-1043`）。vLLM 的 GLM5-next KDA 路径直接调用 `solve_tril(A=A, cu_seqlens=cu_seqlens, output_dtype=k.dtype)`，随后 `recompute_w_u_fwd`（`vLLM-metax/vllm_metax/models/glm5next/metax/ops/third_party/kda/kernels.py:934-940`）。

## KDA 门控 cumsum：chunk 约束与低 shared 搜索空间

`mcoplib/mcoplib/triton_kda.py` 提供两个独立入口（注释说明为避免运行时导入完整 SGLang kernel 包而保留原有布局与 varlen 语义）：`prepare_chunk_indices` 与 `kda_gate_chunk_cumsum`（`mcoplib/mcoplib/triton_kda.py:1-9`；`mcoplib/mcoplib/triton_kda.py:67-77`）。该文件常量 `RCP_LN2 = 1.4426950216293335`（`mcoplib/mcoplib/triton_kda.py:23-23`）。

### 契约与校验

`kda_gate_chunk_cumsum(g, A_log, chunk_size, scale=None, dt_bias=None, cu_seqlens=None, output_dtype=torch.float, chunk_indices=None, lower_bound=None, _use_c500_optimized=True)`（`mcoplib/mcoplib/triton_kda.py:461-523`）：

- `g` 必须四维 `[B, T, H, S]`，否则 `ValueError`。
- varlen 模式要求 packed 张量 `B == 1`，否则 `ValueError`。
- `chunk_size` 必须为 2 的幂（`chunk_size < 1 or chunk_size & (chunk_size-1)` 报错）。
- `cu_seqlens` 非空且未给 `chunk_indices` 时自动 `prepare_chunk_indices`；`NT = cdiv(T, chunk_size)`（dense）或 `len(chunk_indices)`（varlen）。
- 输出 `torch.empty_like(g, dtype=output_dtype or g.dtype)`，默认 `torch.float`。

### softplus 与 gate 激活

`_softplus_fwd(x)` 定义为 `tl.where(x < 20.0, tl.log(1.0 + tl.exp(x)), x)`（`mcoplib/mcoplib/triton_kda.py:315-317`）。vLLM-metax 的 `kda_gate_fwd_kernel` 给出另一种等价参数化（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:25-85`）：

- `b_a = tl.exp(A_log)`；`b_g = g + g_bias`（若 `HAS_BIAS`）。
- 若 `USE_LOWER_BOUND`：`b_y = lower_bound * tl.sigmoid(b_a * b_g)`。
- 否则 `g_scaled = b_g * beta`，`use_linear = g_scaled > threshold`，`sp = tl.where(use_linear, b_g, (1.0/beta)*log(1.0+exp(g_scaled)))`，`b_y = -b_a * sp`。

### C500 搜索空间与配置

- `_GATE_BLOCK_SIZES = (16, 32) if _IS_XCORE1000_OR_1008 else (32, 64)`，注释说明 C500 沿用源 trace 中观察到的低 shared 搜索空间，其他目标保留高 shared 备选（`mcoplib/mcoplib/triton_kda.py:320-327`）。
- `_kda_gate_c500_config` 仅在 MACA xcore1000/1008 且 `(S, BT) == (128, 64)` 时生效：`H==8 && T>=1024 → BS=64,num_warps=2,num_stages=3`；`H==8 → BS=16,num_warps=8,num_stages=3`；`H==64 && T==1 → BS=16,num_warps=1,num_stages=4`；`H==64 → BS=16,num_warps=2,num_stages=3`（`mcoplib/mcoplib/triton_kda.py:429-444`）。
- vLLM-metax 补丁把 `kda_gate_fwd_kernel` 的 autotune 限制为 `BT ∈ [32,64,128]`、`num_warps ∈ [2,4,8,16]`、`num_stages ∈ [2,3]`，明确注释“MACA 不支持上游 32-warp 配置”（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:16-34`）。
- `_IS_XCORE1000_OR_1008` 的判定为 `triton target backend == "maca"` 且 `arch == 80`（`mcoplib/mcoplib/triton_kda.py:80-86`）。

## KDA/GDN chunk 递推：状态布局、decay 与 sub-chunk 并行

### chunk delta h 的状态与路径选择

`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py` 的模块文档（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:1-22`）列出 K=V=128 的专门化路径，`CHUNK_SIZE = 64`（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:34-34`）：

1. C500 上 `_chunk_gated_delta_rule_fwd_kernel_h_k128_fused` 以 `BV=32` 服务 N=4、H=Hg=12、T=8192 的 packed 生产家族；
2. `_chunk_gated_delta_rule_fwd_kernel_h_k128_single_chunk` 服务 N=1、H=Hg=8 的整块单 chunk；
3. `_chunk_gated_delta_rule_fwd_kernel_h_k128_fused` 服务 N=1、H=Hg=8；
4. `_chunk_gated_delta_rule_fwd_kernel_h_k128_tailfree` 在每条序列长度都整除 chunk 时启用：去掉所有 `boundary_check` 工作，并把循环状态维持为转置布局 `[64, BV]`，循环内无需 `tl.trans`；
5. 其他启动使用 `chunk_gated_delta_rule_fwd_kernel_h_blockdim64`。

设备解析与分派：

- `_get_maca_arch` 通过 `libmcruntime.so` 的 `mcExtDeviceGetAttribute` 查询 major/minor 并拼成 `xcoreXXYY`，未知/异常返回 None（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:37-55`）。
- `_is_metax_c500` 缓存设备名判定，返回设备名同时包含 `METAX` 与 `C500`；注释说明 packed H=12 专门化在 C500 与 C600-U 上性能行为相反（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:58-69`）。
- `use_k128_packed_h12` 的精确条件是 `_is_metax_c500(device_index)` 且 `K==128, V==128, T==8192, N==4, H==12, Hg==12, block_v==64, num_warps==4, num_stages==1, g is None, gk is not None, v_new is not None, cu_seqlens is not None`；命中后调用 `k128_fused` 且 `BV=32`，并带 `NT_BUCKET`（`<=32 → 0`、`<=128 → 1`、否则 2）（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-916`）。
- `is_tail_free` 对 `torch.all(lengths % chunk_size == 0)` 做判断；注释明确该检查强制 device sync，因此按 tensor 身份缓存，避免同一 `cu_seqlens` 的重复启动每次付费（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:98-128`）。

### vLLM-metax 的 chunk_delta_h 补丁

`vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py` 的说明：为把 `chunk_delta_h` 控制在 MACA shared-memory 限制内，将 `num_stages` 降到 1；受影响版本为 vLLM 0.32.0（5df63a7203cd），复核日期 2026-10-21（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:7-14`）。补丁替换 `chunk_gated_delta_rule_fwd_kernel_h_blockdim64`，autotune 配置为 `num_warps ∈ [2,4]`、`num_stages ∈ [1]`、`BV ∈ [32,64]`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:28-54`）。

### SGLang 的 chunk_fwd 与 sub-chunk 并行

- `chunk_gated_delta_rule_fwd_intra` 的输入契约：`k` 为 `[B,T,H,K]`、`v` 为 `[B,T,H,V]`、`g` 为 `[B,T,H]`、`beta` 为 `[B,T,H]`、`chunk_size` 默认 64、`BC=16`；返回 `w [B,T,H,K]`、`u [B,T,H,V]`、`A [B,T,H,BT]`（dtype 为 `k.dtype`）（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:341-405`）。
- `chunk_intra.py` 的 `chunk_kda_fwd_intra` 在 `safe_gate` 为真时走 `chunk_kda_fwd_kernel_intra_sub_chunk`（网格 `(NT, NC, B*H)`），否则调用 `chunk_kda_fwd_intra_token_parallel`；`NC = cdiv(BT, BC)`，`Akkd` 分配为 `torch.float32`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:929-981`）。
- mcoplib 的 sub-chunk 并行 kernel 文档：每个 program 拥有一个 `<=BC` token 的对角子块（按 head group），每个 q/k/g/beta 行只读一次，替代 token-parallel 约 8.5x 的 k/g 重复读取（该重复读取占原流量 86%）；pairwise decay 拆分为 `2^(g_i-g0) * 2^(-(g_j-g0))`，使 `Aqk` 与 `Akk` 都写成 fp32 matmul（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:1-17`）。
- 该 kernel 的 varlen 槽位映射通过二分查找每个请求的虚拟槽位区间，避免前缀和表或 CPU 回读；`n = min(BC, eos - off)`、`col0 = local_token % BT`（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:34-62`）。
- 堆叠 dot：`b_j = tl.join(b_qg, b_kbg)` 后 `reshape/permute` 为 `[2*BC, BK]`，与 `b_kg_t` 做 `tl.dot(..., allow_tf32=False)`，一次得到 `Aqk` 与 `Akk`；注释强调不得把乘法精度降到 TF32，若重新引入更快精度模式必须先在 C600 上验证逐元素 Akk 误差（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:90-108`）。写回按 `tri_le`/`tri_lt` 掩码，且 `j>i` 的 Aqk 留给 inter_solve（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:110-118`）。
- 主机侧校验：`BC` 必须是 `>=16` 的 2 的幂且整除 `BT`；空输入直接返回；`cu_seqlens` 必须与 `q` 同设备；`BK = next_power_of_2(K)`；varlen 网格槽位数为 `B*T//BC + N`，dense 为 `B*cdiv(T, BC)`，`num_warps=4`（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:121-164`）。

### native CUDA chunk delta h

`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu` 是保持 K=V=128、BT=64 的原生实现，派生自独立 probe（sha256 前缀 `214be7c6...`），实例化于 `Pool=true, Gqa x Exp2 x Ragged x StateBf16, Streaming=false, Bv=64`；热路径 C500 ragged T8192/N1/H8 的 FP32-state 契约还实例化实验性 128 线程 Bv=16 映射。注释说明 `Pool=true` 形式对每次调用都适用：配合恒等 slot 索引与张量自身 `stride(0)` 可复现 dense 寻址（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1-17`）。`kC500DeviceImage` 在 `__MACA_ARCH__==1000 || 1008` 时为真（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`）。

## 数值稳定与累积契约

### 衰减拆分与溢出边界

sub-chunk 并行版本把 pairwise decay 写成按通道的精确拆分（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:10-17`）：

```text
2^(g_i - g_j) = 2^(g_i - g0) * 2^(-(g_j - g0))
Aqk[i,j] = scale * <q_i * 2^(g_i-g0), k_j * 2^(-(g_j-g0))>   (j <= i)
Akk[i,j] =         <beta_i*k_i * 2^(g_i-g0), k_j * 2^(-(g_j-g0))> (j < i)
```

- `g` 是 chunk-local 的非正 gate cumsum，因此在 `BC=16` 子块内 `g_i-g0 <= 0`；但大负差值仍可能使倒数因子 `1 / 2^(g_j-g0)` 溢出，源码明确写“numerical range validation remains necessary”（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:15-17`）。
- 实现中 `b_dp = exp2(b_g - b_g0)`、`b_dm = 1.0 / b_dp`；零填充的 K 列用 `tl.where(m_k[None,:], ..., 0.0)` 排除出 reduction（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:87-93`）。

### 精度与累加

- **solve_tril**：`tl.dot` 的 `input_precision` 由 `SOLVE_TRIL_DOT_PRECISION` 控制；MACA 上按固定代码为 `ieee`，SGLang `chunk_intra.py` 显式 `ieee`（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:103-106`；`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:25-25`）。
- **sub-chunk stacked dot**：固定 `allow_tf32=False`，注释要求重引更快精度前先在 C600 验证 elementwise Akk 误差（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:101-104`）。
- **recurrent 状态**：`b_h` 以 `[BV, BK]` fp32 累加；每步 q/k/v 转 fp32；L2 norm 加 `1e-6` 稳定项；gate 为按头 `exp(b_g)` 或按通道 `exp(b_gk[None,:])`；`b_v -= sum(b_h*b_k)` 后经 beta 缩放再更新 `b_h`；最终状态可按需存为 fp32 `[N,HV,V,K]`（`mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py:46-153`；`mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py:155-212`）。
- **packed decode**：`state_idx < 0` 时直接写零输出并返回；`x = a + dt_bias`，`softplus_x = where(x <= SOFTPLUS_THRESHOLD, log(1+exp(x)), x)`，`g_val = -exp(A_log)*softplus_x`，`beta_val = sigmoid(b_val)`；`b_h *= exp(g_val)` 后做同样更新（`mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py:254-309`）。
- **gate softplus**：mcoplib `_softplus_fwd` 阈值为 20（`x < 20`），vLLM kda 以 `threshold` 与 `beta` 参数控制线性分支，二者均避免 exp 溢出区（`mcoplib/mcoplib/triton_kda.py:315-317`；`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:77-84`）。

## 变体分派与平台边界

| 变体 | 平台/条件 | 关键配置 | 依据 |
| --- | --- | --- | --- |
| mcoplib inter_solve | xcore1000/1008（backend=maca, arch=80） | 单配置 `BK=32, BV=64, num_warps=2, num_stages=4`，绕过 autotune | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63`；`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:132-143` |
| mcoplib inter_solve（其他） | 非 xcore1000/1008 | `BK∈{32,64}, BV∈{16,32,64,128}, num_warps=1, num_stages=4` 搜索 | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-130` |
| kda gate cumsum | C500 且 `(S,BT)=(128,64)` | 按 H/T 固定 BS/num_warps，`_GATE_BLOCK_SIZES=(16,32)` | `mcoplib/mcoplib/triton_kda.py:322-327`；`mcoplib/mcoplib/triton_kda.py:429-444` |
| vLLM kda_gate | MACA | `num_warps∈[2,4,8,16]`，`BT∈[32,64,128]`，`num_stages∈[2,3]` | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:16-33` |
| vLLM chunk_delta_h | MACA shared-memory 限制 | `num_stages=1`，`num_warps∈[2,4]`，`BV∈[32,64]` | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:28-54` |
| mcoplib chunk_delta_h | C500 packed H=12 | 精确条件命中后 `BV=32` 的 k128_fused；C600-U 回退 generic BV64 | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-916` |
| mcoplib recurrent | 通用 | `BK=next_pow2(K)`、`BV=min(next_pow2(V),32)`、`assert NK==1`、num_stages=3、num_warps=1 | `mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py:155-212` |
| native CUDA chunk h | `__MACA_ARCH__` 1000/1008 | `kC500DeviceImage=true`；K=V=128、BT=64、Bv=64（实验 Bv=16 128 线程） | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1-17`；`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51` |

chunk 尺寸约束汇总：

- `kda_gate_chunk_cumsum` 要求 `chunk_size` 为 2 的幂（`mcoplib/mcoplib/triton_kda.py:480-481`）。
- `chunk_kda_fwd_intra_token_parallel` 要求 `BC` 为 `>=16` 的 2 的幂且整除 `BT`（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:142-143`）。
- SGLang `chunk_kda_fwd_intra` 默认 `BT=64`、`BC=16`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:929-936`）；`chunk_gated_delta_rule_fwd_intra` 固定 `BC=16`（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:382-385`）。
- `triton_sglang_chunk_delta_h.py` 固定 `CHUNK_SIZE=64`，native CUDA 以 BT=64 实例化（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:34-34`；`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1-14`）。

## 未决条件

- **无上机数值验证**：本卡只记录源码声明的精度路径与阈值；`allow_tf32=False` / `ieee` 是否满足下游模型的逐元素误差要求、以及 decay 拆分在长序列大负 gate 下的溢出范围都未验证。
- **SGLang solve_tril 主体未在固定快照内**：`sglang` 快照的 `chunk_fwd.py`/`chunk_intra.py` 给出了融合实现与对 `solve_tril` 的调用，但 vLLM 第三方 FLA `solve_tril` 模块本体不在固定来源中；跨实现一致性需回查对应模块并做数值对比。
- **平台分支的适用范围**：`xcore1000/1008` 门卫只覆盖 C500 系列；C550/C600-U 走默认搜索空间或 generic 路径的结论来自源码条件，未在对应硬件上测量。
- **实验路径**：native CUDA 的 `Pool=true` 与实验性 128-thread Bv=16 映射描述为实验/保留路径，不能等同于生产已验证路径。
- 关联阅读：`causal-conv1d-and-mamba-ssd.md`、`../optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels.md`、`../operators/linear-attention.md`。
