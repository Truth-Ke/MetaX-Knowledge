---
type: Operator
title: 'MACA 采样与投机拒绝内核：McFlashInfer sampling.cuh、mcoplib Gumbel 与框架补丁边界'
description: 'MACA 采样算子深挖：McFlashInfer@4d23f89f 的 sampling.cuh 内核矩阵（SamplingFromProb/TopK/TopP/MinP/TopKTopP、TopPRenorm/TopKRenorm/TopKMask、ChainSpeculativeSampling），wave-64 假设的 DeterministicInclusiveSum（BLOCK_THREADS/64 与 %64==63）与 atomicMin 采样、pivot 逐轮收紧与 Pair{value,count} 二分；明确 sampling.cuh 不含 softmax（消费已归一化 probs）；mcoplib@39511c53 的 triton_gumbel_sample.py（CU≥64 wide profile、compute-bound 1024 分块 vs split、draft noise salt、strict >/最小 token 平局）；vLLM-metax 的 gumbel_sample 与 rejection_sample 补丁（MACA resample block 512、四处 clamp）；SGLang temperature_softmax 分块 Triton 与 renorm 回退，以及哪些路径未做 MACA 适配；status draft，无上机实测。'
tags:
- task.implementation
- task.validation
- task.optimization
- topic.operators
- topic.speculative_decoding
- topic.performance
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fi-sampling
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/sampling.cuh#L37-L1417
  locator: include/flashinfer/sampling.cuh
  role: implementation
- key: fi-sampling-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/sampling.cu#L22-L185
  locator: csrc/sampling.cu
  role: implementation
- key: fi-sampling-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/sampling.py#L30-L1226
  locator: flashinfer/sampling.py
  role: reference
- key: fi-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/utils.cuh#L302-L309
  locator: include/flashinfer/utils.cuh
  role: header
- key: mcoplib-gumbel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_gumbel_sample.py#L10-L479
  locator: mcoplib/triton_gumbel_sample.py
  role: implementation
- key: vllm-gumbel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/gumbel_sample.py#L1-L82
  locator: vllm_metax/patch/enhancement/performance/gumbel_sample.py
  role: implementation
- key: vllm-rejection
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L1-L484
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: implementation
- key: vllm-cmake
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L211-L248
  locator: CMakeLists.txt
  role: constraint
- key: sglang-temp-softmax
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/sampling/temperature_softmax.py#L1-L170
  locator: python/sglang/kernels/ops/sampling/temperature_softmax.py
  role: implementation
- key: sglang-sampling-init
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/sampling/__init__.py#L38-L70
  locator: python/sglang/kernels/ops/sampling/__init__.py
  role: implementation
- key: sglang-renorm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/sampling/renorm_triton.py#L1-L172
  locator: python/sglang/kernels/ops/sampling/renorm_triton.py
  role: implementation
- key: sglang-reject
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/reject_sampling.py#L1-L295
  locator: python/sglang/kernels/ops/speculative/reject_sampling.py
  role: implementation
- key: sglang-spec-sampling
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/sampling.py#L15-L65
  locator: python/sglang/kernels/ops/speculative/sampling.py
  role: implementation
- key: sglang-spec-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh#L32-L190
  locator: python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh
  role: header
aliases:
- McFlashInfer sampling.cuh
- DeterministicInclusiveSum wave64
- TopPSamplingFromProb pivot
- TopKRenormProb binary search
- ChainSpeculativeSampling
- triton_gumbel_sample
- vLLM rejection_sample 512
- SGLang temperature_softmax
- 采样 kernel MACA
- 投机拒绝采样
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: mcflashinfer-pivot-sampling
  operator: sampling_from_prob
  match:
    backend: mcflashinfer
    probs: normalized
    algorithm: pivot-binary-search
    wave_size: 64
    top_k: 'int > 0'
    top_p: 'float (0,1]'
    min_p: 'float [0,1]'
  pending:
  - C500/C550 上机正确性与 top_k/top_p/min_p 边界复测（含 max_top_k_rounds 未达 k 时 success=false）
  - 确定性扫描 64-lane wave 假设在 C500/C550 实测确认
  boundary: 'sampling.cuh 只消费已归一化 probs（不含 softmax）；确定性扫描硬编码 64-lane wave（offset<64、threadIdx.x%64==63）；TopKMaskLogits 只掩码不归一；不支持 32-lane 后端索引。'
  semantics: 'pivot 从 0 起逐轮在 pred(x) 上做 BlockScan/确定性 CDF 采样，pivot=max(pivot, probs[sampled])；Pair{value,count} 统计 >pivot 的和与计数，count<k 停止；TopP 用累加和 q<top_p；MinP 用 pivot=max_p*min_p；最终 atomicMin 选采样 id。'
  fields:
    probs: 已归一化的概率张量 [b, vocab]；不减温度、不做 softmax
    uniform_samples: 外部分配的 uniform 行数决定 max_top_k_rounds/max_top_p_rounds
    deterministic_scan: SamplingTempStorage 中 BLOCK_THREADS/64 大小的 64-lane 前缀和存储
  evidence:
  - fi-sampling
  - fi-sampling-cu
  - fi-sampling-py
  - fi-utils
- id: mcflashinfer-renorm-prob
  operator: sampling_renorm
  match:
    backend: mcflashinfer
    algorithm: binary-search-renorm
    wave_size: 64
    top_k: 'int > 0'
    top_p: 'float (0,1]'
  pending:
  - C500/C550 上机数值对比与低概率/平局边界复测
  boundary: 'TopPRenormProbKernel/TopKRenormProbKernel 用 low/high 二分与 min_gt_low/max_le_high 不变式求归一化因子；normalizer=ptx_rcp(max(sum_low,1e-8))；TopKMaskLogits 只掩码不做归一化。'
  semantics: '在 probs 上按阈值掩码后二分求和并重标定到概率和 1；Top-k/Top-p 重归一化核与仅掩码的 TopKMaskLogits 区分。'
  fields:
    probs: 已归一化概率张量
    normalizer: 'ptx_rcp(max(sum_low, 1e-8))'
  evidence:
  - fi-sampling
- id: mcflashinfer-chain-speculative
  operator: chain_speculative_sampling
  match:
    backend: mcflashinfer
    draft_tokens: 'int >= 0'
    residual: relu-target-minus-draft
    wave_size: 64
  pending:
  - C500/C550 上机接受/拒绝统计与 bonus token 路径复测
  boundary: '按 draft token i=0..num_speculative_tokens-1 判 u*p < q 接受，首次拒绝 pos=i；残差用 relu(target-draft) 采样首个拒绝位；bonus token 无 draft 时 p=0；其余位置填 -1；SGLang JIT tree_speculative_sampling_target_only 以 vec_size=gcd(4,vocab)、deterministic 模板实例化。'
  semantics: '统计 accepted/emitted；残差质量归一后从 relu(target-draft) 采样替换 token；FlashInfer API 接收 [b, num_speculative_tokens(+1), vocab] 概率与 [b, num_speculative_tokens+1] uniform。'
  fields:
    uniform_samples: '形状 [b, num_speculative_tokens+1]'
    target_probs: '形状 [b, num_speculative_tokens(+1), vocab]'
    draft_probs: '同形状目标概率，bonus token 行可为空'
  evidence:
  - fi-sampling
  - fi-sampling-py
  - sglang-reject
  - sglang-spec-sampling
  - sglang-spec-cuh
variants: []
claims:
- id: sampling-kernel-matrix
  kind: code
  section: McFlashInfer 采样与拒绝内核矩阵
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-sampling
  - fi-sampling-cu
  - fi-sampling-py
  - fi-utils
  locator: McFlashInfer/include/flashinfer/sampling.cuh:37-101
  note: 'sampling.cuh 只消费已归一化 probs，不含 softmax kernel（flashinfer/sampling.py 文档示例自行 torch.softmax(logits)）；内核含 SamplingFromProb、TopK/TopP/MinP/TopKTopP SamplingFromProb、TopPRenorm/TopKRenorm/TopKMaskLogits、ChainSpeculativeSampling；BLOCK_SCAN_WARP_SCANS/BLOCK_REDUCE_WARP_REDUCTIONS；DISPATCH_COMPUTE_CAP_NUM_THREADS: compute_capacity.first>=8→1024 否则 512；SamplingTempStorage deterministic_scan[BLOCK_THREADS/64]，DeterministicInclusiveSum 硬编码 64-lane wave（offset<64、threadIdx.x%64==63、threadIdx.x/64）；DeviceSamplingFromProb 用 BlockReduce+BlockScan/DeterministicInclusiveSum+BlockAdjacentDifference+atomicMin(sampled_id)。'
- id: pivot-binary-search
  kind: code
  section: Pivot 二分与 Top-k/Top-p/Min-p/重归一化
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-sampling
  locator: McFlashInfer/include/flashinfer/sampling.cuh:287-1226
  note: 'TopKSamplingFromProbKernel 以 pivot=0 起逐轮用 x>pivot 采样并 pivot=max(pivot,probs[sampled])，Pair{value,count} 统计 >pivot 总和与计数，count<k 停止，max_top_k_rounds 内未达 k 则 success=false；TopP 用累加和 q<top_p 判定；MinP 先求 max_p 再 pivot=max_p*min_p 以 >=pivot 采样；TopPRenormProbKernel/TopKRenormProbKernel 用 low/high 二分与 min_gt_low/max_le_high 不变式，normalizer=ptx_rcp(max(sum_low,1e-8))；TopKMaskLogits 只掩码不归一。'
- id: chain-rejection
  kind: code
  section: 投机链式采样与残差重采样
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-sampling
  - fi-sampling-py
  - sglang-reject
  - sglang-spec-sampling
  - sglang-spec-cuh
  locator: McFlashInfer/include/flashinfer/sampling.cuh:1228-1349
  note: 'ChainSpeculativeSampling 按 draft token i=0..num_speculative_tokens-1 判 u*p < q 接受，首次拒绝 pos=i；统计 accepted/emitted；从 relu(target-draft) 残差用 DeviceSamplingFromProb 采样首个拒绝位输出，bonus token 无 draft 时 p=0；其余位置填 -1；FlashInfer API chain_speculative_sampling 接收 [b, num_speculative_tokens(+1), vocab] 概率与 [b, num_speculative_tokens+1] uniform；SGLang JIT tree_speculative_sampling_target_only 以 vec_size=gcd(4,vocab)、deterministic 模板实例化并传 threshold_single/threshold_acc；classic kernel 有 BLOCK_VERIFICATION（arXiv 2403.10444 思路）prefix_prob=min(prefix_prob*p/q,1) 与 residual_mass 分支。'
- id: gumbel-triton
  kind: code
  section: mcoplib Triton Gumbel 采样与 vLLM 补丁路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-gumbel
  - vllm-gumbel
  - vllm-rejection
  - vllm-cmake
  locator: mcoplib/mcoplib/triton_gumbel_sample.py:10-479
  note: '_get_profile: num_cu=multi_processor_count 默认 32，wide=num_cu>=64，chunk_align=2048(wide)/8192，programs_per_cu=4，random_use_split=not wide，num_warps=2(wide)/4；compute_bound = not all_greedy and not random_use_split，compute-bound 用 _COMPUTE_BOUND_CHUNK=1024；noise salt=1<<30 使 draft 与 target 噪声错开；fp64 用 -log(-log(u))，fp32 用 -log(-log1p(-u))；ties 用 strict > 保留首个、归约与最终再取最小 token id；all_greedy 且无 logits_cache 时直接 logits.argmax(-1)；vLLM gumbel 补丁仅在 USE_PRECOMPILED_KERNEL 导入 mcoplib，otherwise 上游；vLLM rejection 补丁把 MACA resample block 从 1024 限到 512 并在 idx/state/block/slot 四处 clamp。'
- id: sglang-softmax-renorm
  kind: code
  section: SGLang 软最大/重归一化路径与 MACA 适配边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-temp-softmax
  - sglang-sampling-init
  - sglang-renorm
  locator: sglang/python/sglang/kernels/ops/sampling/temperature_softmax.py:1-170
  note: 'temperature_softmax 仅在 temperatures 非空且运行时命中非 CUDA 后端标识时启用（sglang/python/sglang/kernels/ops/sampling/__init__.py:49-54），否则先除温度再 cake_softmax 或 torch.softmax；_MIN_BLOCK=2048, _TARGET_CTAS=512, ROW_LIMIT=32；_split_geometry: splits=min(cdiv(512,rows), max(1,cdiv(vocab,2048)))，block=max(2048,next_pow2(cdiv(vocab,splits)))，num_splits=cdiv(vocab,block)；rows>32 或单 split 回退 torch.softmax；三 kernel：partial_max_sumexp (rows,splits,num_warps=8)、combine (rows,num_warps=1)、normalize (rows,splits,num_warps=8)；renorm_triton/top_p_renorm_triton 为通用 Triton 回退（BLOCK_SIZE=1024，按 pivot probs>=pivot 掩码+分块求和+归一），非 MACA 专用；vLLM csrc/libtorch_stable/sampler.cu 无 MetaX/MACA/xcore 字符串，含其它厂商 wave 与两段式 top-k 阈值，不应当作 MACA 采样证据。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-sampling
  - mcoplib-gumbel
  - vllm-rejection
  - sglang-reject
  locator: McFlashInfer/include/flashinfer/sampling.cuh:107-143
  note: 'wave-64 的确定性扫描与 atomicMin 采样、pivot 轮次上限、Gumbel 的 fp32/fp64 变换差异与 salt、vLLM 512 resample 上限、SGLang temperature_softmax 的 rows<=32 与单 split 回退是主要边界；未测的硬件行为不能按源码注释直接认定。'
gaps:
- 未在 C500/C550/C600-U 上运行 sampling.cuh 的 TopK/TopP/MinP/Renorm/Chain 测试，也未测 deterministic 扫描与 cub BlockScan 的性能差异；SamplingTempStorage 的 BLOCK_THREADS/64 在 64-lane wave 上的实际归约顺序未与硬件验证。
- mcoplib triton_gumbel_sample.py 未在 C600-U（32 AP）与 C500 上测 wide/narrow profile、fp64/fp32 吞吐与数值差异；fp32 `-log(-log1p(-u))` 的分布/数值含义仅按源码记录，未做统计验证。
- vLLM rejection 补丁的 "MACA resample block 512 稳定" 是源码注释声明，未获得原始故障复现或上机复测；`RESAMPLE_BLOCK_SIZE` 常量本身在补丁中未出现（需在上游 rejection_sampler_utils 中核对替换方式）。
- SGLang `speculative_sampling_classic_kernel` 的 BLOCK_VERIFICATION 分支只读了前半部分，未逐行核对所有输出写回；`tree_speculative_sampling_target_only` 的 C++ 端阈值语义（threshold_single/threshold_acc）需结合 sgl_kernel/speculative/sampling.cuh 全文。
- McFlashInfer sampling.cuh 中 `GetCudaComputeCapability()` 在 MACA 上返回值取决于运行时对 `cudaDevAttrComputeCapabilityMajor/Minor` 的映射（flashattn 源码用 major==10 判定 xcore1000），未实测该返回值是否恒 >=8。
---
# MACA 采样与投机拒绝内核：McFlashInfer sampling.cuh、mcoplib Gumbel 与框架补丁边界

## 核心结论与范围

本卡覆盖 MACA 上可核的采样/拒绝内核：`McFlashInfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006` 的 `include/flashinfer/sampling.cuh` 与绑定 `csrc/sampling.cu`；`mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de` 的 `mcoplib/triton_gumbel_sample.py`；`vLLM-metax@2b99eff7` 的 `gumbel_sample.py`/`rejection_sample.py` 补丁与 `CMakeLists.txt`；`sglang@1c1ca8ba` 的 `ops/sampling/` 与 `ops/speculative/` 路径。算子契约总览见 [sampling](../operators/sampling.md)；硬件见 [c500](../../../metax/hardware/guides/c500.md) 与 [c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)。

- **`sampling.cuh` 不含 softmax**：它消费的是**已归一化概率**（`flashinfer/sampling.py` 的文档示例先 `torch.softmax(logits, dim=-1)` 再调用，`:778,803,808`）。MACA 上的 softmax/温度缩放由 SGLang `temperature_softmax.py`、`cake_softmax` 或框架 `torch.softmax` 承担；把 softmax 归到 `sampling.cuh` 是错误归因。
- **采样内核是“pivot 逐轮收紧 + block 级 CDF 扫描 + atomicMin”**：`TopK/TopP/MinP/TopKTopP` 从 `pivot=0` 起，每轮用 `DeviceSamplingFromProb` 在 `pred(x)` 为真的元素上做 block-wide 前缀和与二分，再以 `pivot=max(pivot, probs[sampled_id])` 收紧阈值；`max_top_k_rounds/max_top_p_rounds` 由外部分配的 `uniform_samples` 行数决定（`McFlashInfer/csrc/sampling.cu:54,79,130`）。
- **确定性扫描硬编码 64-lane wave**：`SamplingTempStorage` 的 `deterministic_scan[BLOCK_THREADS / 64]`（`McFlashInfer/include/flashinfer/sampling.cuh:87`）与 `DeterministicInclusiveSum` 中的 `offset < 64`、`threadIdx.x % 64 == 63`、`threadIdx.x / 64`（`:107-180`）直接假设每 warp 64 lane；在 32-lane 后端上这套索引是错误的，在 MACA wave-64 上则正好匹配。
- **Gumbel 路径有宽的 CU 分档**：`mcoplib/mcoplib/triton_gumbel_sample.py` 以 `multi_processor_count >= 64` 判宽/窄两套 profile（`:28,44-56`）；宽档走 compute-bound 单 pass（`_COMPUTE_BOUND_CHUNK=1024`），窄档走 split-KV + reduce；`all_greedy` 且无 logits cache 时直接 `logits.argmax(-1)`（`:393`）。
- **MACA 的补丁边界清晰**：vLLM `rejection_sample.py` 把 resample block 从上游 1024 限到 512 并在四处加 clamp（注释称 MACA 上 1024 会间歇性触发 device-side memory violation，`:8-31`）；`vLLM-metax/csrc/libtorch_stable/sampler.cu` 虽被编入扩展，但文件内无任何 MetaX/MACA/xcore 门控，含其它厂商的 wave 与两段式 top-k 阈值，**不能当作 MACA 采样实现证据**。

## McFlashInfer 采样与拒绝内核矩阵

### 内核清单

`include/flashinfer/sampling.cuh`（CUB 依赖：`block_adjacent_difference.cuh`、`block_reduce.cuh`、`block_scan.cuh`，`:21-23`；文件头标注 MetaX 2025 修改，`:2`）：

| 内核/函数 | 行段 | 作用 | 输入/输出要点 |
|---|---|---|---|
| `SamplingTempStorage` | `:83-101` | 每 block 临时存储 | `union { deterministic_scan[BLOCK_THREADS/64]; BlockScan; BlockReduce<T>; BlockReduce<Pair<T>>; BlockAdjacentDifference<bool>; }`；`sampled_id`、`block_aggregate {value, pair, max_p}` |
| `DeterministicInclusiveSum` | `:107-180` | 确定性 block 前缀和 | 64-lane wave 内 `__shfl_up_sync` 做 Kogge-Stone，`__shfl_xor_sync` 做后缀，`smem_prefix_sum[threadIdx.x/64]` 存每 warp 和；`threadIdx.x < 64` 再扫 warp 和；输出 `smem[tx/64]+thread_excl+thread_data` |
| `DeviceSamplingFromProb` | `:188-252` | 阈值内概率的 block 采样 | 计算 `prob_greater_than_threshold[j]=pred? prob:0`、`valid`；BlockReduce 求和；若 `aggregate+aggregate_local > u` 则确定性扫描或 `BlockScan::InclusiveSum`；`greater_than_u[j] = (inclusive_cdf[j]+aggregate > u) && valid[j]`；`BlockAdjacentDifference` 找首真；`atomicMin(&sampled_id, ...)`；`aggregate += aggregate_local` |
| `SamplingFromProbKernel` | `:254-286` | 无 top-k/p 的采样 | 直接 `DeviceSamplingFromProb`（pred 恒真），返回 `sampled_id` |
| `TopKSamplingFromProbKernel` | `:290-374` | top-k 采样（逐轮 pivot） | `k` 来自 `top_k_arr` 或 `top_k_val`；`for round < max_top_k_rounds`；`u=uniform_samples[round*batch+bx]*q`；pred `x>pivot`；`pivot=max(pivot, probs[bx*d+sampled_id])`；`Pair<DType> aggregate_gt_pivot` 统计 `x>pivot` 的 `{sum,count}`；`count<k` 停止；`success` 标记 |
| `TopPSamplingFromProbKernel` | `:376-458` | top-p 采样 | `top_p` 来自 `top_p_arr`；`pivot` 同上；累加 `aggregate_gt_pivot`；按 `q<top_p` 判断是否接受该轮采样（`:439-446`） |
| `MinPSamplingFromProbKernel` | `:462-538` | min-p 采样 | 先求 `max_p`（BlockReduce Max），`pivot=max_p*min_p`，pred `x>=pivot` 在全概率上采样（不重新归一化） |
| `TopKTopPSamplingFromProbKernel` | `:543-626` | top-k + top-p 联合采样 | `k` 与 `p` 同时生效；每轮在 `x>pivot` 上采样并用 `Pair` 统计；`count<k` 或 `p` 条件检查 |
| `TopPRenormProbKernel` | `:799-912` | top-p 重新归一化 | 求 max；`low/high` 二分阈值；`min_gt_low/max_le_high` 不变式；`normalizer=math::ptx_rcp(max(sum_low,1e-8))`（`:858`）；`pivot=low`；输出 `(probs[j] > pivot) ? probs[j]*normalizer : 0` |
| `TopKMaskLogitsKernel` | `:915-1038` | top-k 对数掩码 | 二分求阈值，`logits` 中不在 top-k 的置 `-inf`，不做 softmax/归一化 |
| `TopKRenormProbKernel` | `:1040-1160` | top-k 重新归一化 | 与 `TopPRenormProbKernel` 同构二分，`Pair` 统计 `{sum,count}`；`min_gt_low==max_le_high` 停止；`ptx_rcp` 归一 |
| `ChainSpeculativeSampling` | `:1228-1349` | 投机链式采样 | 见“投机链式采样与残差重采样” |
| Launcher | `:628-777,1162-1226,1352-1417` | host 模板实例与 launch | `SamplingFromProb`、`ParallelSamplingFromProb`、`TopKSamplingFromProb`、`TopPSamplingFromProb`、`MinPSamplingFromProb`、`TopKTopPSamplingFromProb`、`TopPRenormProb`、`TopKRenormProb`、`TopKMaskLogits`、`ParallelTopPSamplingFromProb`、`ChainSpeculativeSampling` |

### 线程数与 wave-64 假设

`DISPATCH_COMPUTE_CAP_NUM_THREADS`（`McFlashInfer/include/flashinfer/sampling.cuh:46-53`）：

```cpp
if (compute_capacity.first >= 8) { constexpr uint32_t BLOCK_THREADS = 1024; }
else                             { constexpr uint32_t BLOCK_THREADS = 512; }
```

`GetCudaComputeCapability()` 读取 `cudaDevAttrComputeCapabilityMajor/Minor`（`McFlashInfer/include/flashinfer/utils.cuh:302-309`）。`top_k_renorm_probs`/`top_k_mask_logits` 等 launcher 走这个宏（`McFlashInfer/include/flashinfer/sampling.cuh:677-678,757-758,1187-1188,1209-1210`）；而 `TopPRenormProb`、`SamplingFromProb`、`TopP/MinP/...` 有的直接写死 `BLOCK_THREADS=1024`（`:631,653,704,730,1165,1356,1385`）。在 MACA 上 `cudaDevAttrComputeCapabilityMajor` 的具体返回值未在本仓注释中给出，但 flashattn 的 `flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:209` 用 `dprops.major == 10` 判定 xcore1000 系列，说明 MACA 运行时以 `major*100+minor` 报告 ISA 代际（xcore1000 为 10.0）；若该行为一致，则 `compute_capacity.first=10 >= 8`，`BLOCK_THREADS=1024`。

**wave-64 硬编码**：

- `SamplingTempStorage` 的 `deterministic_scan[BLOCK_THREADS / 64]`：1024 线程时 16 个槽；若按 32-lane warp 计算应为 32 个槽，但代码固定 `/64`（`:87`）。
- `DeterministicInclusiveSum`（`:107-180`）：第一层 `offset=1..32` 的 `__shfl_up_sync` 与 `offset=32..1` 的 `__shfl_xor_sync` 覆盖 64 lane；`if (threadIdx.x % 64 == 63) thread_exclusive_prefix_sum = 0;`（`:126-128`）；`smem_prefix_sum[threadIdx.x / 64] = warp_sum;`（`:141`）；第二层只让 `threadIdx.x < 64` 扫 warp 和（`:144-173`）；每 warp 64 lane。
- `DeviceSamplingFromProb` 的 `BlockAdjacentDifference` 与 `atomicMin` 都按 `BLOCK_THREADS` 配置，不直接依赖 warp 宽度；但 `DeterministicInclusiveSum` 只在 `DETERMINISTIC=true` 时被调用（`:106-108`）。
- `csrc/sampling.cu` 的绑定把 `deterministic` 作为参数透传（`:22-37,44-62,69-87,94-113,120-141,148-181`）；`uniform_samples` 形状决定 `max_top_k_rounds/max_top_p_rounds/max_rounds`：`uniform_samples.size(0)`（`:54,79,130`），`chain_speculative` 校验 `[batch, num_speculate_tokens+1]`（`:60-62`）。调用方必须给足轮数，否则 `success=false`。

**为什么用确定性扫描**：CUB `BlockScan` 的归约顺序由实现决定，换实现/换编译器可能改变浮点累加顺序；`DeterministicInclusiveSum` 用固定 Kogge-Stone 顺序，保证同一输入下 CDF 的舍入一致，进而使 `atomicMin` 选中的 token 稳定。代价是比 `BlockScan` 慢（源码注释：“slower than the cub::BlockScan, but it is deterministic”，`:103-106`），且只在 `DETERMINISTIC=true` 时启用。

## Pivot 二分与 Top-k/Top-p/Min-p/重归一化

### Top-k/Top-p/Min-p 的逐轮采样

以 `TopKSamplingFromProbKernel`（`McFlashInfer/include/flashinfer/sampling.cuh:290-374`）为例：

```
k = top_k_arr ? top_k_arr[bx] : top_k_val
q = 1; pivot = 0
for round = 0 .. max_top_k_rounds-1:
    sampled_id = d - 1
    u = uniform_samples[round * batch_size + bx] * q
    aggregate = 0
    for i = 0 .. ceil_div(d, BLOCK_THREADS*VEC_SIZE)-1:
        probs_vec.load(...)
        DeviceSamplingFromProb(i, d, x -> x > pivot, u, probs_vec, aggregate, &temp_storage)
        if aggregate > u: break
    sampled_id = temp_storage.sampled_id
    pivot = max(pivot, probs[bx*d + sampled_id])
    Pair<DType> aggregate_gt_pivot {0, 0}
    for i ...:
        probs_gt_pivot[j] = {(probs_vec[j] > pivot) ? probs_vec[j] : 0,
                             (probs_vec[j] > pivot && idx < d)}
        aggregate_gt_pivot += BlockReduce<Pair>::Sum(probs_gt_pivot)
    q = aggregate_gt_pivot.value
    if aggregate_gt_pivot.count < k: break
```

要点：

- **每轮 `u` 按 `q` 缩放**：`q` 是上一轮 `> pivot` 的概率和（`aggregate_gt_pivot.value`），`u = uniform * q` 把下一次采样限制在剩余概率质量内；这是“拒绝采样 + 阈值收紧”的精确实现，不是近似。
- **pivot 单调不减**：`pivot=max(pivot, probs[sampled_id])`，因此每轮至少排除一个 token（或并列的 `>=` 批量）；若大量 token 概率相同，`x > pivot` 严格大于会一次排除所有等于 pivot 的，`count<k` 时提前结束并令 `success=true`；若 `count>=k` 且轮数耗尽，`success=false`（`:371-383`）。
- **`Pair<DType>` 同时累加概率和与计数**：`Pair::operator+` 在 `:67-74`；`BlockReduce<Pair>` 的 `Sum` 对整个 block 归约，`aggregate_gt_pivot.count` 决定是否还多于 k 个候选。
- **Top-p**（`:376-458`）把 `count<k` 换成与 `top_p` 的和比较（`if (float(q) < top_p)` / `if (float(q) >= top_p)`，`:439-446`），即当 `>pivot` 的总概率降到 `top_p` 以下时结束；它不在 kernel 内重归一化，返回的 `sampled_id` 来自 `u` 对当前 `q` 的缩放采样。
- **Min-p**（`:462-538`）先 `BlockReduce<Max>` 求 `max_p`（`:486-488`），再 `pivot=max_p*min_p`（`:494`），然后在全概率上 `pred(x) = x >= pivot` 做单轮 `DeviceSamplingFromProb`（无逐轮 pivot 更新），因为 `>= pivot` 的集合一次性确定。
- **`TopKTopPSamplingFromProbKernel`**（`:543-626`）同时保留 `Pair` 与 `top_p` 判定；具体结束条件见 `:563-617`（本卡只确认它同时检查 `count<k` 与 `top_p` 条件，未逐行展开所有分支）。

### Renorm/Mask 的二分

`TopPRenormProbKernel`（`:799-912`）与 `TopKRenormProbKernel`（`:1040-1160`）：

```
max_val = BlockReduce<Max>(probs)
low = 0; high = max_val; sum_low = 1
// f(x) = #{p > x}（TopK）或 Σ_{p > x} p（TopP），单调不增
do {
    mid = (low + high) / 2
    min_gt_low = high; max_le_high = low
    for each chunk:
        threadlocal_sum += BlockReduce<Pair>( (p > mid) ? {p, 1} : {0, 0} )   // TopK
        // 或 TopP：BlockReduce<T>( (p > mid) ? p : 0 )
        min_gt_low = min(min_gt_low, p where p > low)
        max_le_high = max(max_le_high, p where p <= high)
    if (TopK: count >= k; TopP: sum >= top_p) { low = mid; sum_low = ... }
    else { high = min(mid, max_le_high) }
} while (min_gt_low != max_le_high)
normalizer = math::ptx_rcp(max(sum_low, 1e-8))     // TopP :858；TopK :1102
pivot = low
out = (p > pivot) ? p * normalizer : 0
```

- 不变式：`f(low) >= 阈值`、`f(high) < 阈值`；`min_gt_low` 是 `p>low` 的最小值，`max_le_high` 是 `p<=high` 的最大值；当二者相等时，二分区间被精确夹到相邻不同概率值之间，`pivot=low` 给出“保留集合恰为 `p>low`”的精确阈值（注释见 `:1077-1083`）。
- TopP 的 `sum_low` 在满足 `sum >= top_p` 时更新为 `threadlocal_sum.value`，否则 `high=min(mid,max_le_high)`；TopK 的 `threadlocal_sum` 是 `Pair`，用 `count>=k` 更新 `low` 并记录 `sum_low`（`:1094-1099`）。
- `ptx_rcp(max(sum_low, 1e-8))` 即用硬件倒数近似；源码用 `max(...,1e-8)` 防止零除。`TopKMaskLogitsKernel`（`:915-1038`）不做归一化，只输出被掩码的 logits（按阈值置 `-inf`）。
- `TopPRenormProb`/`TopKRenormProb` 的 launcher 在 `:1162-1203`；`TopKMaskLogits` 在 `:1204-1226`；`ParallelTopPSamplingFromProb`（`:1352-1377`）与 `TopPSamplingFromProb` 共享 kernel 但按 `rg`（row indices）并行，用于 batch 小于可用并行度时按行拆分。

## 投机链式采样与残差重采样

### `ChainSpeculativeSampling`

`McFlashInfer/include/flashinfer/sampling.cuh:1228-1349`：

```
row_idx = blockIdx.x; tx = threadIdx.x
pos = num_speculative_tokens
for i = 0 .. num_speculative_tokens-1:
    draft_id = draft_token_ids[row_idx * num_speculative_tokens + i]
    q = target_probs[(row_idx*(num_speculative_tokens+1)+i)*d + draft_id]
    p = draft_probs[(row_idx*num_speculative_tokens+i)*d + draft_id]
    u = uniform_samples[row_idx*(num_speculative_tokens+1)+i]
    if (u * p < q): output_token_ids[row_idx*(N+1)+i] = draft_id
    else: pos = i; break
emitted_token_num = pos; accepted_token_num = pos
for i = pos .. num_speculative_tokens-1:
    re-check u*p < q; if accept: ++accepted_token_num
tx==0: output_accepted_token_num[row]+=accepted_token_num; output_emitted_token_num[row]+=emitted_token_num
// residual distribution relu(target_probs - draft_probs)
sum_relu_q_minus_p = BlockReduce<Sum>( max(q_vec - p_vec, 0) )
u = uniform_samples[row*(N+1) + min(pos+1, N)] * sum_relu_q_minus_p
sample from relu(q-p) using DeviceSamplingFromProb(pred x>0, u, ...)
output_token_ids[row*(N+1)+pos] = sampled_id     // first rejected / bonus
pos++ ; for (; pos < N+1; ++pos) output_token_ids[...] = -1
```

- **接受判据**是 `u * p < q`：若 draft 概率 `p` 与 target 概率 `q` 满足该式，则接受 draft token；否则在 `pos=i` 处首次拒绝并停止接受循环。`accepted_token_num` 在首次拒绝后仍会扫描剩余位置统计“若接受则会有多少”，用于指标；`emitted_token_num=pos` 是实际输出长度。
- **残差重采样**：在首次拒绝位置 `pos`，用 `relu(target_probs - draft_probs)` 作为未归一化残差分布，`u = next_uniform * Σ relu`；`DeviceSamplingFromProb` 的 pred 为 `x>0`，直接按残差概率选 token，不做显式归一化（block CDF 的 `aggregate` 累积到 `>u` 即选中）。`pos == num_speculative_tokens`（全部 draft 被接受）时 `p_vec` 不加载（没有 draft 概率），即 `p=0`、残差就是 target 本身。
- **输出对齐**：`output_token_ids` 长度 `N+1`（`N=num_speculative_tokens`）；接受的前 `pos` 个 draft token 写入 `[0..pos-1]`，首个拒绝/奖励 token 写入 `[pos]`，其余 `-1` 填充（`:1308-1331`）。
- `uniform_samples` 形状 `[batch, N+1]`（`McFlashInfer/csrc/sampling.cu:60-62`）；`draft_probs` `[batch, N, V]`、`target_probs` `[batch, N+1, V]`（`:56-71`）。`deterministic` 决定 `DeviceSamplingFromProb` 内是否走 `DeterministicInclusiveSum`。
- `McFlashInfer/flashinfer/sampling.py:1116-1160` 的 `chain_speculative_sampling` 是该 C++ kernel 的 Python 包装；`McFlashInfer/flashinfer/sampling.py:339-371` 的 custom op 注册 `chain_speculative_sampling`。

### SGLang 的投机路径

- **`tree_speculative_sampling_target_only`**（`sglang/python/sglang/kernels/ops/speculative/sampling.py:33-65`）：`vec_size = math.gcd(4, target_probs.shape[-1])`（`:49`），`load_jit("speculative_sampling", vec_size, deterministic, cuda_files=["speculative/sampling.cuh"], cuda_wrappers=[("sample", f"tree_speculative_sampling_target_only<{vec_size}, {deterministic_cpp}>")], extra_dependencies=["flashinfer"])`（`:15-29`）；参数含 `threshold_single: float=1.0`、`threshold_acc: float=1.0`（`:45-46`），默认 `deterministic=True`（`:47`）。
- **`jit/include/sgl_kernel/speculative/sampling.cuh`**（`:32-190`）：`template <typename DType, uint32_t Threads, BlockScanAlgorithm Scan, BlockReduceAlgorithm Reduce>` 与 `tree_speculative_sampling_target_only<VecSize, Deterministic>`（`:41-44`）；接受条件 `has_target_mass && (coin < prob_acc / threshold_acc || target_prob_single >= threshold_single)`（`:92`）；残差 `BlockReduce<Sum>(max(q-p,0))`（`:134`）；`__syncthreads` 在 `:135,147,184`。
- **`speculative/reject_sampling.py`**（`:6-128` 读到的前半）：`speculative_sampling_classic_kernel` 支持 `BLOCK_VERIFICATION: tl.constexpr = False`（`:34`）与 `BLOCK_REDUCE: tl.constexpr = 4096`（`:35`）；`BLOCK_VERIFICATION` 分支用 `prefix_prob = min(prefix_prob * p / q, 1.0)`（`:72`）与 `residual_mass = Σ max(prefix_prob*p_next - q_next, 0)`（`:89-110`），`accept_prob = residual_mass / (residual_mass + 1.0 - prefix_prob)`（`:111-112`）；这是 Algorithm 2 风格的树验证（注释引用 arXiv 2403.10444）。非 `BLOCK_VERIFICATION` 路径与 `McFlashInfer::ChainSpeculativeSampling` 的链式逻辑类似；本卡只核对到该文件前半（`:1-128`），未展开后续普通分支。
- **MACA 适配说明**：`reject_sampling.py` 与 `sampling.cuh` 没有 `is_maca`/xcore 门控，属于跨后端通用 Triton/CUDA-style 实现；`sample` 的 `vec_size` 取 `gcd(4, vocab)`，与 `McFlashInfer` 的 `std::gcd(16/sizeof(DType), d)` 不同（`sglang/python/sglang/kernels/ops/speculative/sampling.py:49` vs `McFlashInfer/csrc/sampling.cu` 的 `vec_size` 推导在 `sampling.py` 包装层，非 `.cu`）；不能把两者的 `VEC_SIZE` 计算混用。

## mcoplib Triton Gumbel 采样与 vLLM 补丁路径

### `mcoplib/mcoplib/triton_gumbel_sample.py`

文件顶部常量（`:10-32`）：

| 常量 | 值 | 含义 |
|---|---|---|
| `_TL_RAND_MIN` | `4.6566127342e-10` | `tl.rand` fp32 最小正值；用于 clamp 0 抽取，避免 `log(0)` |
| `_DRAFT_NOISE_SALT` | `1 << 30` | drafting 时 `pos += salt`，使 draft 与 target 的 Gumbel 噪声流错开（`verification 是概率比检验而非 Gumbel 耦合`） |
| `_INT32_MAX` | `2147483647` | 平局归约哨兵 |
| `_WIDE_CU_THRESHOLD` | `64` | `multi_processor_count >= 64` 用 wide profile |
| `_COMPUTE_BOUND_CHUNK` | `1024` | compute-bound 单 pass 的 vocab 分块 |
| `_SPLIT_BLOCK_SIZE` | `1024` | split kernel 的 `BLOCK_SIZE` |

`_get_profile(device_index)`（`:43-56`）：

```
num_cu = torch.cuda.get_device_properties(device_index).multi_processor_count   // 异常时 32
wide = num_cu >= 64
Profile(num_cu, num_warps = 2 if wide else 4,
        chunk_align = 2048 if wide else 8192,
        programs_per_cu = 4,
        random_use_split = not wide)
```

**CU 分档**：宽档（如 C600-U 32 AP? 注意 `num_cu` 来自设备属性，C500 的 AP 数可能为 32/28 等，需以实际查询为准；源码规则是 `>=64` 才 wide，因此 32 AP 的设备走 narrow：`chunk_align=8192, random_use_split=True, num_warps=4`）。窄档把随机采样拆成 split-KV 网格（`random_use_split=True`），宽档走 compute-bound 单 pass（`COMPUTE_BOUND`）。

`_temperature_kernel`（`:59-82`）：`temperature == 0.0 || temperature == 1.0` 时直接 return（不读 logits，避免多余带宽）；`logits /= temperature`（fp32）。`apply_temperature` 的 `BLOCK_SIZE=8192`，grid `(num_tokens, cdiv(vocab, 8192))`（`:85-100`）。

Gumbel 采样 kernel（`:126-283`）：

- `token_idx = program_id(0)`、`split_idx = program_id(1)`；`ALL_GREEDY` 时 `temp=0, gumbel_seed=0`（`:157-159`）；否则读 `expanded_idx_mapping`、`temperature`、`seed`、`pos`；`IS_DRAFTING` 时 `pos += _DRAFT_NOISE_SALT`（`:169-171`）；`gumbel_seed = tl.randint(seed, pos)`（`:171`）。注意 `IS_DRAFTING` 只影响噪声流（`pos` 加 salt），不改温度/映射。
- `logits_cache` 若传入，先存**温度前的 logits**（`x` 未除温度前写入 cache，`:195-197,229-230`），以便 draft/target 复用。
- **噪声生成**：`USE_FP64` 时 `u = tl_rand64(...)`（`tl.randint4x` 拼 64-bit，`scale=1/2^64`，`includes_zero=False` 时 clamp `2.2250738585072014e-308`，`:104-115`），`g = -tl.log(-tl.log(u))`；fp32 时 `u = tl_rand32(...)`（`tl.rand`，clamp `_TL_RAND_MIN`，`:119-123`），`g = -tl.log(-tldevice.log1p(-u))`（`:207-212`）。**注意 fp32 与 fp64 的分布表达不同**：fp64 用 `log(u)`，fp32 用 `log1p(-u)`（二者在分布上等价于对 `1-u` 做变换，但因 seed 固定，同一 seed 会产生不同噪声；源码未解释为何不同，本卡只记录不推断）。
- `COMPUTE_BOUND`：单 pass 处理整个 split 的 `BLOCK_SIZE=1024` 块，`tl.max(x, axis=0, return_indices=True)` 得局部最大值与索引（`:189-214`）；`COMPUTE_BOUND=False`：循环 `off in range(start,end,BLOCK_SIZE)`，维护 `acc_val/acc_idx`，严格 `x > acc_val` 更新（`:246-248`），最后 `best = tl.max(acc_val)`，`best_idx = tl.min(tl.where(acc_val == best, acc_idx, _INT32_MAX))`（`:251-253`）——平局取最小 token id；`best_idx` clamp 到 `[0, vocab-1]`（`:256`）。
- `SINGLE_SPLIT` 时直接写 `out_ptr`（int64）；否则写 `local_argmax [num_tokens, num_splits]`（int32）与 `local_max [num_tokens, num_splits]`（fp32/fp64）（`:259-264`）。`_gumbel_reduce_kernel`（`:266-293`）按 split 取 max，`best_idx = tl.min(tl.where(mask & (vals == best), idxs, _INT32_MAX))`（`:290`）再次取最小 token id，`best_idx` clamp 后写 int64。
- `_precompile_once`（`:298-356`）在非 CUDA graph capture 时预热多组 `k`（batch 行数）、`greedy_opts` 与 `compute_bound` 形状（`:315-355`）；`gumbel_sample`（`:358-479`）主入口：
  - `all_greedy and logits_cache is None` → `logits.argmax(dim=-1).view(-1)`（int64）快路径，不启动 kernel（`:391-393`）。
  - 计算 `compute_bound = (not all_greedy) and (not prof.random_use_split)`；若 compute-bound：`chunk_size=1024`、`num_splits=cdiv(vocab,1024)`；否则 split：`target_programs = num_cu*programs_per_cu`、`max_splits=cdiv(vocab,align)`、`num_splits=max(1,min(cdiv(target_programs,num_tokens),max_splits))`、`chunk_size=cdiv(cdiv(vocab,num_splits),align)*align`、`num_splits=cdiv(vocab,chunk_size)`（`:407-423`）。
  - `single_split = num_splits == 1`；single 时 `local_argmax=local_max=sampled` 占位；否则分配 `[num_tokens,num_splits]` 缓冲（`:425-434`）。
  - launch `_gumbel_sample_split_kernel[(num_tokens,num_splits)](..., SINGLE_SPLIT=single_split, IS_DRAFTING=is_drafting, APPLY_TEMPERATURE=apply_temperature, USE_FP64=use_fp64, PER_TOKEN_COL=per_token_col, ALL_GREEDY=all_greedy, COMPUTE_BOUND=compute_bound, BLOCK_SIZE=1024, num_warps=prof.num_warps, num_stages=1)`（`:436-464`）；非 single 时 launch `_gumbel_reduce_kernel[(num_tokens,)](..., BLOCK_SPLITS=next_pow2(cdiv(vocab,1024)), num_warps=1)`（`:466-478`）。
  - 要求 `all_greedy` 由 CPU 侧决定（`temperature == 0`），不能在 GPU 上同步判断（`:132-135` 注释）。
- **输入契约与 `logits_cache`**：`gumbel_sample` 断言 `logits_cache.size(-1) >= vocab_size`（`:137-142`）；`logits_cache` 形状 `[max_num_reqs, num_cols, vocab_size]`，`logits_cache_col` 可为标量或每 token（`:197-199`）；`PER_TOKEN_COL` 为真时按 token 取列，否则用标量列（`:176-179`）。

### vLLM-metax 补丁

1. **`vllm_metax/patch/enhancement/performance/gumbel_sample.py`**（`:1-82`）：
   - 只有在 `mx_envs.USE_PRECOMPILED_KERNEL` 为真且 `from mcoplib.triton_gumbel_sample import gumbel_sample` 成功时才设 `use_optimized_gumbel_sample=True`（`:28-35`）；否则 `from vllm.v1.worker.gpu.sample.gumbel import gumbel_sample`（`:37-38`）。
   - `_sample_random`（`:41-78`）：`use_fused_sampler` 时若 `self.use_flashinfer` 走 `flashinfer_sample(processed_logits, top_k, top_p)`，否则 `xpu_sample`；否则先 `apply_top_k_top_p(processed_logits, top_k, top_p, has_topp_only_rows=...)`，再调用 `gumbel_sample(processed_logits, self.sampling_states.temperature.gpu, self.sampling_states.seeds.gpu, pos, apply_temperature=False, is_drafting=False, use_fp64=self.use_fp64_gumbel, all_greedy=np.all(temperature.np[idx_mapping_np] == 0.0))`（`:58-78`）。
   - 注释说明该补丁 reviewed vLLM 0.33.0 / MCOPLIB 0.4.14，仅在 `USE_PRECOMPILED_KERNEL=1` 尝试导入 MCOPLIB；source mode 不加载 MCOPLIB，回退上游 sampler（`:5-16,76-79`）。
2. **`vllm_metax/patch/bugfix/triton_support/rejection_sample.py`**（`:1-430`）：
   - 文件头（`:6-31`）：MACA 上 speculative-decode rejection resampling 使用 **512-token block**；上游 `RESAMPLE_BLOCK_SIZE=1024` 在 MACA 上会间歇性触发 device-side memory violations，512 稳定；补丁安装在 provider module `rejection_sampler_utils`，并保留 **MC3-15766 的四处 clamp** 围绕 expanded logits、request state、resample blocks、sampled output slots；删除条件：MACA 可稳定运行 1024 或上游提供平台可调 block size。
   - `_insert_resampled_kernel`（`:59-140`，带 `@patch(..., "_insert_resampled_kernel")` 与 `@triton.heuristics({"num_logits": ..., "max_num_reqs": ...})`，`:47-58`）：`num_sampled = load(num_sampled_ptr + req_idx)`、`resample_token_idx = start_idx + num_sampled`；`idx_in_range = min(max(resample_token_idx,0), max(num_logits-1,0))` 后读 `expanded_idx_mapping`（`:90-93`）；`state_in_range = min(max(req_state_idx,0), max(max_num_reqs-1,0))` 后读 `temp`（`:96-99`）；`resampled_max_block_idx = tl.argmax(resampled_local_max, axis=0)`，NaN 先映射到 `-inf`（`:119-123`）；`block_in_range = min(resampled_max_block_idx, max(resample_num_blocks-1,0))`（`:124-127`）后读 `resampled_local_argmax`；`slot_in_range = min(max(num_sampled,0), max(sampled_stride-1,0))` 后写 `sampled`（`:132-138`）。这四处 `min/max` 就是注释说的四 clamp。
   - `rejection_sample`（`:142-430`）：`VOCAB_BLOCK_SIZE = 8192`（`:241`），`vocab_num_blocks = cdiv(vocab_size, 8192)`，`padded_vocab_num_blocks = next_pow2(vocab_num_blocks)`（`:241-243`）；`target_local_argmax/target_local_max/target_local_sumexp/draft_local_max/draft_local_sumexp` 形状 `[num_logits, vocab_num_blocks]`（`:245-257`）；先 `_compute_local_logits_stats_kernel[(num_logits, vocab_num_blocks)](..., BLOCK_SIZE=8192, HAS_DRAFT_LOGITS=has_draft_logits)`（`:259-281`）；`use_block_verification` 时计算 `cumulative_log_p` 与 `_compute_cumulative_log_p_kernel[(num_reqs,)]`（`:290-315`）；后续还有 `_compute_local_residual_mass_kernel` 与 `_rejection_kernel`/`_resample_kernel` 等调用（本卡未逐行展开 `:300-430`）。
   - 补丁 **未定义** `RESAMPLE_BLOCK_SIZE` 常量本身；它替换的是上游 `rejection_sampler_utils` 中的函数，实际 block size 常量位于上游模块（`resample_num_blocks` 作为参数传入），因此“512”的确切落点在补丁注释与上游符号的组合中，需在 repo 的 vLLM 版本中核对。
3. **`vLLM-metax/CMakeLists.txt`**：`csrc/libtorch_stable/sampler.cu` 被加入 `VLLM_STABLE_EXT_SRC`（`:211-236`）；`USE_MACA` 额外追加 `cooperative_topk.cu` 与 `cuda_view_compat.cpp`（`:239-248`）。但 `csrc/libtorch_stable/sampler.cu` 文件内 **没有任何** `metax/maca/xcore/mxc` 字符串（grep 无命中），其 `topKPerRowDecodeDeviceLengthAware` 等路径含非 MetaX 厂商的 wave64/wave32 注释与 带 950 字样的两段式阈值常量（`:97,651-670`），属于随上游带入的通用代码；MACA 实际采样路径由 Python 补丁（gumbel/rejection）与 `cooperative_topk.cu` 的 per-row fallback（CMake 注释 `:240-241`）承担，不能把 `sampler.cu` 的 `top_k_per_row_*` 当作 MACA 特化实现。
4. **`vllm_metax/patch/AUDIT.md`**（若引用）总结了补丁激活条件与删除条件（例如 gumbel 仅在 `USE_PRECOMPILED_KERNEL=1` 激活；rejection 的 512 限制与四 clamp 保留），本卡不依赖审计文档作技术证据，仅以源码补丁与 CMake 为准。

## SGLang 软最大/重归一化路径与 MACA 适配边界

### `temperature_softmax`

`sglang/python/sglang/kernels/ops/sampling/__init__.py:43-61` 的 `softmax(logits, temperatures)`：

```
if temperatures is not None and logits.is_cuda and <非 CUDA 后端运行时标识>:
    from sglang.kernels.ops.sampling.temperature_softmax import temperature_softmax
    return temperature_softmax(logits, temperatures)
if temperatures is not None:
    logits = logits / temperatures
if cake_softmax supports: return cake_softmax(logits)
return torch.softmax(logits, dim=-1)
```

`temperature_softmax.py` 常量与几何（`:8-10,90-96`）：

| 常量 | 值 | 作用 |
|---|---|---|
| `_MIN_BLOCK` | 2048 | 最小 block 宽度 |
| `_TARGET_CTAS` | 512 | 目标 CTA 数（split 上限的分子） |
| `ROW_LIMIT` | 32 | 行数超过 32 回退 `torch.softmax` |

```
_splits = min(cdiv(512, rows), max(1, cdiv(vocab_size, 2048)))
block   = max(2048, next_pow2(cdiv(vocab_size, splits)))
num_splits = cdiv(vocab_size, block)
```

`temperature_softmax(logits, temperatures)`（`:99-170`）：先校验 `logits.ndim==2`、`dtype==float32`、`rows>0`、`vocab>0`、`rows<=ROW_LIMIT`、`stride(1)==1`、`is_cuda`、`temperatures` 形状/stride/dtype/device 均匹配；任一失败回退 `torch.softmax(logits / temperatures, dim=-1)`（`:112,122,126`）；`num_splits==1` 也回退（`:125-126`）。三 kernel：

1. `_partial_max_sumexp_kernel[(rows, num_splits)](..., BLOCK=block, num_warps=8)`（`:14-42,139-148`）：每 split 计算 `x = logits / t`；`block_max = tl.max(x, axis=0)`；`safe_block_max = where(block_max == -inf, 0.0, block_max)`；`block_sum = Σ where(mask, exp(x - safe_block_max), 0)`；写 `partial_max[row,split]`、`partial_sum[row,split]`。
2. `_combine_kernel[(rows,)](..., BLOCK=next_pow2(num_splits), num_warps=1)`（`:45-64,150-156`）：`m_all = max(partial_max)`；`s_all = Σ where(mask, s * exp(m - m_all), 0)`；写 `row_max/row_sum`。
3. `_normalize_kernel[(rows, num_splits)](..., BLOCK=block, num_warps=8)`（`:67-87,158-168`）：`p = exp(x / t - m) / s`；写 `probs`。
   - 注意 `max` 归约与 `exp` 分两步：先按 split 算局部 `max` 与以局部 max 平移的 `sum`，再用 combine 以全局 max 重标定，避免跨 split 溢出；`safe_block_max` 防止全 masked split 的 `-inf - (-inf)` 产生 NaN。
   - 该路径仅在“非 CUDA 后端运行时标识”时启用；在 MACA 上是否命中取决于 `torch.version.<backend>` 字段（`sglang/python/sglang/kernels/ops/sampling/__init__.py:49`），本卡不假设其值。未命中时回退 `logits / temperatures` + `cake_softmax`/`torch.softmax`，后者由框架通用实现承担。

### `renorm_triton.py` / `top_p_renorm_triton.py`

- `renorm_triton.py`（`:1-172`）声明为通用后端兼容回退（docstring 首行提到非 CUDA 兼容，不含 MACA 特化）：`_BLOCK_SIZE=1024`（`:11`）；`_mask_and_partial_sum_kernel[(batch, num_chunks)]`（`:15-37`）对每行每 chunk 取 `probs >= pivot` 保留，写 `out` 与 `partial_sums[row,chunk]`；`_normalize_kernel[(cdiv(numel,1024),)]`（`:39-60`）按 `values / row_sum` 归一；`top_p_renorm_probs_triton`/`top_k_renorm_probs_triton` 先用 PyTorch 设备端排序/前缀和求 pivot，再调用上述两 kernel（`:92-172`）。
- `top_p_renorm_triton.py`（`:1-140`）同样是通用回退：`_BLOCK_SIZE=1024`（`:11`），`top_p_renorm_probs_triton` 用 PyTorch 求排序/累计和得 pivot，Triton 做掩码、部分和与归一（`:54-125`）。
- **适配边界**：这两个文件没有 `is_maca`/xcore/设备名门控，属于通用 Triton 回退，不是 MACA 专用优化；它们的 `probs >= pivot` 与 `McFlashInfer` 的 `p > pivot`（严格大于）在并列概率的边界上不同，调用方不能假设两者语义完全一致。`top_p_renorm_probs_triton` 的 docstring 还说明排序/前缀和为了 100K+ 词表规模交由 PyTorch 设备 kernel，Triton 只做带宽密集的掩码/归一（`:54-60`）。
- **SGLang 的其他采样算子**：`ops/sampling/` 下还有 `murmur_hash.py`、`temperature_softmax.py`、`denoiser_statistics.py` 等；`cake_kernels/sampling.py` 的 `softmax` 是另一后端 kernel 选择路径（`sglang/python/sglang/kernels/ops/sampling/__init__.py:38-41,58-61`），本卡不展开其内部实现。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| `DeterministicInclusiveSum` 的 64-lane 固定扫描 | 固定 Kogge-Stone 归约顺序，CDF 舍入跨运行/实现一致 | 比 CUB `BlockScan` 慢；硬编码 `/64` 与 `%64==63`；`deterministic_scan` 大小 `BLOCK_THREADS/64` | 求和顺序固定但不同于顺序求和；`atomicMin` 选最小 token id 保证并列确定性 | 32-lane 后端会索引错位；`BLOCK_THREADS` 不是 64 倍数时槽数错；非确定性调用时走 CUB，结果可能不同 | block/线程 |
| Pivot 逐轮采样（TopK/TopP/TopKTopP） | 不需要全量排序，每轮排除 `>pivot` 集合；`Pair` 同时算概率和与计数，`success` 可检测轮数不足 | 最坏 `max_top_k_rounds` 轮；每轮两次全 vocab 遍历（采样 + 统计）；`uniform_samples` 行数决定上限 | 精确拒绝采样；`pivot=max(pivot, probs[sampled])` 单调；`u*q` 缩放保持概率比例；浮点累加用 block reduce，顺序影响末位 | 词表大且 k/top_p 小（分布平坦）时轮数多；`max_top_k_rounds` 不够会 `success=false` 并返回最后 sampled_id；`top_p` 不重归一化时下游需知道概率未归一 | block/grid |
| Renorm 二分（`TopPRenormProbKernel`/`TopKRenormProbKernel`） | 不对全词表排序，O(log(max/min)) 次线性扫描；`min_gt_low==max_le_high` 精确停在相邻概率值 | 每轮全 vocab 读取 + block reduce；`low/high` 浮点中点可能多次迭代；`ptx_rcp` 硬件近似 | `f(low)>=阈值, f(high)<阈值` 不变式；`normalizer=ptx_rcp(max(sum_low,1e-8))` 近似倒数；`top_p`/`top_k` 的保留集合为 `p>pivot` | `max_val==0` 或全零概率时 `sum_low=1` 初始值导致行为需核对；`pivot` 附近存在大量相等概率时 `min_gt_low/max_le_high` 夹逼可能退化为多轮；`ptx_rcp` 与 `__fdividef` 精度差异 | block/线程 |
| Gumbel 采样与 MU/argmax 等价 | 用 `logits + gumbel` 的 argmax 实现无放回采样的精确分布；`all_greedy` 走 `argmax` 快路径；`logits_cache` 复用温度前 logits | 需要每 token 生成 `[vocab]` 噪声并做一次全局 max；fp64 路径 64-bit RNG 成本高；`_precompile_once` 预热多个 k 形状 | `g = -log(-log(u))`（fp64）或 `-log(-log1p(-u))`（fp32）；`logits + g` 的 argmax 与按 softmax(logits) 采样同分布；`-inf` 屏蔽用 `where(mask, x+g, -inf)`；平局取最小 token id | `temperature==0` 且非 `all_greedy` 时 `temp != 0.0` 判断会跳过除法/噪声，但 `ALL_GREEDY` 需调用方保证；`USE_FP64` 与 fp32 的噪声表达不同；`num_splits` 改变 split 归约顺序，跨 block 的浮点 max 与 tie 规则需一致 | grid/kernel |
| Split-KV Gumbel + `_gumbel_reduce_kernel` | 窄档按 `num_cu*programs_per_cu` 摊到多个 split，提高小 vocab/大 token 并行度 | 需要额外 `local_argmax/local_max` 缓冲与一次 reduce kernel；`chunk_align=8192` 使小 vocab 至少 1 split；`num_splits=1` 时走 SINGLE_SPLIT 省缓冲 | 归约取 max，平局取 `idxs` 最小；`best_idx` clamp `[0,vocab-1]`；`local_max` fp32/fp64 与主 kernel `USE_FP64` 一致 | 大 vocab（如 128K）在 32 AP 设备上 `num_splits = cdiv(vocab, 8192)` 可能只有 16 个 split，parallelism 不足或过；`chunk_align` 过大导致 `num_splits` 变化，影响性能与 precompile 形状 | grid/launch |
| vLLM rejection 512 block + 四 clamp | 避开 MACA 上 1024 block 的 device-side memory violation（源码注释）；四处 `min/max` 保证越界指针不被解引用 | 512 比 1024 多一倍 block 数（或更少每块工作）；clamp 掩盖了上游越界根因；只覆盖 `_insert_resampled_kernel` 的索引/状态/块/槽 | 不改变采样分布；`idx_in_range`/`state_in_range`/`block_in_range`/`slot_in_range` 在越界时夹到合法边界，可能重复映射；`NaN` max 映射 `-inf` 防 `argmax` 越界 | 上游修复后应删除 clamp；`num_logits==0` 时 `max(num_logits-1,0)=0` 仍可能读 0 地址（需上游保证非空）；512 是否对所有 MACA SKU 稳定未复测 | host/kernel |
| `temperature_softmax` split + combine + normalize | 低行数下把每行 split 到 512 CTA 目标，提高并行；局部 max 避免跨 split 溢出 | 三次 kernel launch + 两块临时 `[rows,num_splits]`；`rows<=32` 限制；`t`/logits 设备/stride 不匹配即回退 | 与 `softmax(logits/t)` 数学等价；`safe_block_max` 处理全 masked split；combine 用全局 max 重标定；`exp` 由 Triton 生成，精度与 `torch.softmax` 可能有末位差 | `rows>32`、非 fp32、单 split 全走 `torch.softmax`；`vocab<2048` 必然单 split；启用条件依赖非 CUDA 后端标识，在 MACA 是否命中未验证 | host/grid |

## 纠偏与适用边界

1. **`sampling.cuh` 不包含 softmax**：它只做“已归一化 probs”上的采样/拒绝/重归一化。`flashinfer/sampling.py` 的文档示例在调用前显式 `torch.softmax`；不要因为名字是 sampling 就把它当作 softmax 内核。
2. **`DISPATCH_COMPUTE_CAP_NUM_THREADS` 的 `major >= 8` 是 CUDA-style 计算能力判断**：在 MACA 上 `GetCudaComputeCapability` 返回的是 `cudaDevAttrComputeCapabilityMajor/Minor`，需以实际运行时为准；本卡不把 `1024` 线程当作 MACA 上的必然结果，但可以说若 MACA 返回 major=10（与 flashattn 对 xcore1000 的判定一致）则走 1024。
3. **wave-64 不是通用假设**：`DeterministicInclusiveSum` 与 `SamplingTempStorage` 的 `/64` 是 wave-64 专用；若移植到 32-lane 后端必须改 `offset<64`、`%64`、`/64` 以及 `deterministic_scan` 大小，否则前缀和错位。
4. **TopP/MinP 的语义差异**：`MinPSamplingFromProbKernel` 的 `pivot=max_p*min_p` 后使用 `x >= pivot`（`McFlashInfer/include/flashinfer/sampling.cuh:506`），而 `TopPRenormProbKernel`/`TopKRenormProbKernel` 使用 `p > pivot`；`renorm_triton.py`/`top_p_renorm_triton.py` 又使用 `probs >= pivot`。不同实现边界点（等于 pivot）是否保留不同，不能混用。
5. **`ChainSpeculativeSampling` 的残差不显式归一化**：`DeviceSamplingFromProb` 的 `aggregate` 直接累加 `relu(q-p)`，`u = uniform * Σ relu`，选中后不除以 `Σ relu`；`output_token_ids` 只存 id，因此无归一化误差传播到概率，但若复用该 kernel 做别的输出需注意。
6. **mcoplib Gumbel 的 fp32/fp64 噪声公式不同**：fp32 `-log(-log1p(-u))` 与 fp64 `-log(-log(u))` 不是同一表达式；不要假设同一 seed 下 fp32 与 fp64 产生相同噪声，也不要把 fp64 的公式当作 fp32 的数学简化。
7. **vLLM `sampler.cu` 不是 MACA 证据**：`CMakeLists.txt` 虽把 `csrc/libtorch_stable/sampler.cu` 编入，但文件内无 MetaX/MACA/xcore 门控，含其它厂商的 wave 与两段式 top-k 阈值；MACA 采样路径是 `gumbel_sample.py`/`rejection_sample.py` 补丁与 `cooperative_topk.cu` 的回退，不要把 `sampler.cu` 中的 `top_k_per_row_prefill/decode` 直接归为 MACA 实现。
8. **vLLM rejection 的 512 是经验值**：注释声明上游 1024 会间歇性触发 device-side memory violations；本卡只记录该声明，不据此推断根因（越界、寄存器/私有内存、block 调度等未定位）。四处 clamp 的 `min/max` 也不能当作正确性修复，仅是把越界索引夹到合法边界。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/sampling.cuh:37-101,107-180,188-252,254-626,799-1160,1228-1349,1352-1417`；`McFlashInfer/csrc/sampling.cu:22-185`；`McFlashInfer/flashinfer/sampling.py:30-402,778,803,808,1116-1180`；`McFlashInfer/include/flashinfer/utils.cuh:302-309` |
| `mcoplib` | `maca-deepdive-mcoplib-39511c53` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_gumbel_sample.py:10-56,59-100,103-123,126-293,298-356,358-479` |
| `vLLM-metax` | `maca-deepdive-vllm-metax-2b99eff7` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/patch/enhancement/performance/gumbel_sample.py:1-82`；`vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:1-140,142-300`；`vLLM-metax/CMakeLists.txt:211-248`；`vLLM-metax/csrc/libtorch_stable/sampler.cu:97,651-670` |
| `sglang` | `maca-deepdive-sglang-1c1ca8ba` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/ops/sampling/temperature_softmax.py:8-10,14-96,99-170`；`sglang/python/sglang/kernels/ops/sampling/__init__.py:38-61`；`sglang/python/sglang/kernels/ops/sampling/renorm_triton.py:11-172`；`sglang/python/sglang/kernels/ops/sampling/top_p_renorm_triton.py:11-125`；`sglang/python/sglang/kernels/ops/speculative/reject_sampling.py:6-128`；`sglang/python/sglang/kernels/ops/speculative/sampling.py:15-65`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh:32-190` |

## 未决问题与验证边界

- **未上机验证**：McFlashInfer 各 sampling kernel（尤其 `DeterministicInclusiveSum` 的 64-lane 归约、`atomicMin` 的确定性）未在 C500/C550/C600-U 上跑正确性与性能；`sampling.cuh` 的 `GetCudaComputeCapability` 在 MACA 返回的 `major` 未实测。
- **mcoplib Gumbel**：`_get_profile` 的 `num_cu >= 64` 分档在 C500（32 AP 档）与 C600-U（32/28 AP）上都会走 narrow（`random_use_split=True, chunk_align=8192, num_warps=4`）；但 `num_cu` 来自 `torch.cuda.get_device_properties().multi_processor_count`，在 C600-U 的 AP 报告存在 28/32 争议（见 [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)），若该属性返回 64 则分档会翻转，需实测。`fp32` 路径 `-log(-log1p(-u))` 的分布与 fp64 `-log(-log(u))` 的偏差未做统计与数值对拍。
- **vLLM rejection 512**：补丁注释声明 1024 在 MACA 上会触发 device-side memory violations，但本卡未获得原始故障日志或复现脚本；四处 clamp 的上游根因、以及 `resample_num_blocks` 参数如何从上游 512 派生，需结合 vLLM 0.33/0.34 的 `rejection_sampler_utils.py` 源码核对（本仓只有补丁文件，未含上游模块）。
- **SGLang 采样路径**：`temperature_softmax` 的启用依赖 `torch.version` 后端字段；MACA 上该字段是否非空未确认，因此实际可能走 `torch.softmax`。`renorm_triton.py`/`top_p_renorm_triton.py` 的 `probs >= pivot` 与 `McFlashInfer` 的 `p > pivot` 在并列值上的差异未做用例对比。`reject_sampling.py` 的 `BLOCK_VERIFICATION` 后半与普通分支未逐行核对，`tree_speculative_sampling_target_only` 的 `threshold_single/threshold_acc` 语义只读到 `sglang/python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh:92` 的判定表达式。
- **关联卡**：[sampling](../operators/sampling.md)、[flash-attention](../operators/flash-attention.md)、[maca-reduce-norm-softmax-topk-collectives](../optimizations/maca-reduce-norm-softmax-topk-collectives.md)、[mcflashinfer-planner-cascade-and-mla-cooperative](../optimizations/mcflashinfer-planner-cascade-and-mla-cooperative.md)、[c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)。
