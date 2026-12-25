---
type: Optimization
title: 'MACA Scan 类流水线：前缀和、分段扫描与线性注意力 GDN/KDA/Mamba'
description: 跨 sglang/vLLM-metax/mcPytorch/mcoplib/McFlashInfer 的 scan 类合并：MoE 对齐的 Blelloch 与两级 warp 前缀和、atomic 直方图与 lower_bound 等价、CUB BlockScan 与 mcPytorch 二进制前缀扫描、McFlashInfer 的 merge_indptr/o_indptr/work_indptr host 预计算与持久化归并、Mamba/SSM 的 float2 (a,b) 仿射复合 scan 与跨 chunk 运行前缀、causal_conv1d 环形 SMEM 交换、GDN/KDA 线性注意力分块状态递推（kC500DeviceImage=xcore1000/1008、C500 vs C600-U 相反调参、xcore1000 KDA 白名单、vLLM fused_kda_decode 未编入/32-bit 掩码）、Thomas 串行负例；含 SMEM/寄存器方程、单轮时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。
tags:
- task.optimization
- task.design
- task.validation
- topic.operators
- topic.attention
- topic.performance
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: sglang-moe-align
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu#L56-L238
  locator: python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu
  role: implementation
- key: sglang-moe-align-dispatch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu#L480-L570
  locator: python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu
  role: implementation
- key: sglang-moe-permute
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu#L37-L83
  locator: python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu
  role: implementation
- key: sglang-causal-conv
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh#L135-L412
  locator: python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh
  role: implementation
- key: sglang-fla-recurrent
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/fused_recurrent.py#L15-L180
  locator: python/sglang/kernels/ops/attention/fla/fused_recurrent.py
  role: implementation
- key: sglang-fla-wy
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/wy_fast.py#L22-L112
  locator: python/sglang/kernels/ops/attention/fla/wy_fast.py
  role: implementation
- key: sglang-fla-chunk-intra
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/chunk_intra.py#L29-L370
  locator: python/sglang/kernels/ops/attention/fla/chunk_intra.py
  role: implementation
- key: sglang-fla-cumsum
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/cumsum.py#L20-L100
  locator: python/sglang/kernels/ops/attention/fla/cumsum.py
  role: implementation
- key: vllm-selective-scan
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L19-L437
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: vllm-selective-scan-header
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan.h#L108-L112
  locator: csrc/libtorch_stable/mamba/selective_scan.h
  role: header
- key: vllm-moe-align
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu#L27-L337
  locator: csrc/libtorch_stable/moe/moe_align_sum_kernels.cu
  role: implementation
- key: vllm-kda
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu#L70-L170
  locator: csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-kda-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/torch_bindings.cpp#L565-L572
  locator: csrc/libtorch_stable/torch_bindings.cpp
  role: implementation
- key: vllm-build
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L210-L240
  locator: CMakeLists.txt
  role: supporting
- key: mcpytorch-scan-utils
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/ScanUtils.cuh#L12-L78
  locator: aten/src/ATen/cuda/ScanUtils.cuh
  role: header
- key: mcpytorch-tensor-topk
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh#L32-L163
  locator: aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh
  role: implementation
- key: mcpytorch-topk-cumsum
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/TensorTopK.cu#L347-L445
  locator: aten/src/ATen/native/cuda/TensorTopK.cu
  role: implementation
- key: mcpytorch-scan-dim
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ScanUtils.cuh#L440-L480
  locator: aten/src/ATen/native/cuda/ScanUtils.cuh
  role: implementation
- key: mcoplib-moe-scatter
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_scatter_dynamic_quant.cu#L15-L31
  locator: op/moe_scatter_dynamic_quant.cu
  role: implementation
- key: mcoplib-moe-scatter-scan
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_scatter_dynamic_quant.cu#L145-L190
  locator: op/moe_scatter_dynamic_quant.cu
  role: implementation
- key: mcoplib-moe-scatter-stable
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_scatter_dynamic_quant.cu#L685-L720
  locator: op/moe_scatter_dynamic_quant.cu
  role: implementation
- key: mcoplib-chunk-gated
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L44-L100
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-plan
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L170-L215
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L487-L620
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L897-L945
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1320-L1560
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-triton-chunk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L34-L64
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-triton-chunk-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L820-L900
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-triton-kda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L16-L105
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-kda-test
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L12-L120
  locator: unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: supporting
- key: mcflashinfer-scheduler
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/scheduler.cuh#L491-L590
  locator: include/flashinfer/attention/scheduler.cuh
  role: implementation
- key: mcflashinfer-scheduler-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/scheduler.cuh#L1268-L1295
  locator: include/flashinfer/attention/scheduler.cuh
  role: implementation
- key: mcflashinfer-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill.cuh#L523-L546
  locator: include/flashinfer/attention/prefill.cuh
  role: implementation
- key: mcflashinfer-mla-xc1500
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_kernels_xcore1500.cuh#L65-L85
  locator: include/flashinfer/attention/mla_kernels_xcore1500.cuh
  role: implementation
- key: mcflashinfer-mla-xc1000
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_kernels_xcore1000.cuh#L48-L80
  locator: include/flashinfer/attention/mla_kernels_xcore1000.cuh
  role: implementation
- key: mcflashinfer-cascade
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/cascade.cuh#L649-L670
  locator: include/flashinfer/attention/cascade.cuh
  role: implementation
- key: gpubenchmark-thomas
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://github.com/MetaX-MACA/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/thomas/cuThomasBatch.cu#L70-L96
  locator: benchmarks/Compute/thomas/cuThomasBatch.cu
  role: implementation
- key: gpubenchmark-fft
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://github.com/MetaX-MACA/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/fft1D_512.h#L17-L60
  locator: benchmarks/Compute/fft/fft1D_512.h
  role: implementation
aliases:
- maca-scan-prefix-linear-attention
- moe_align_block_size
- Blelloch prefix scan
- McFlashInfer indptr plan
- selective_scan_fwd
- chunk_gated_delta_rule_fwd_h
- causal_conv1d
- GDN KDA chunk scan
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: prefix-sum-and-histogram-algebra
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-moe-align
  - sglang-moe-align-dispatch
  - sglang-moe-permute
  - vllm-moe-align
  - mcoplib-moe-scatter
  - mcoplib-moe-scatter-scan
  - mcpytorch-scan-utils
  - mcpytorch-tensor-topk
  note: 前缀和是 (int,+) 结合幺半群；MoE 对齐先把每专家计数 CEILDIV 到 block_size 再 exclusive prefix，使每个 block 只含一个 expert。sglang 按 numel<1024&&E<=64 走 small_batch、E<=1024 走 Blelloch/两级 warp、E>1024 走 v2 EPT=2/4/8；vLLM 用 cub::BlockScan ExclusiveSum（batched/通用/small_batch）；mcoplib moe_scatter 用 WarpInclusiveScan64/8 与 BlockScan；已排序输入下 lower_bound(e)=#(id<e) 可免 atomic；atomicAdd 直方图决定 expert 内 token 顺序非确定。mcPytorch 用 ballot+popcll 的 binary prefix scan（MACA 64-bit）。
- id: scan-smem-and-timeline
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-moe-align
  - sglang-moe-align-dispatch
  - vllm-moe-align
  - mcpytorch-topk-cumsum
  - mcpytorch-scan-dim
  note: sglang v1 SMEM=(E+(E+1)+round_up_pow2(E)+32)*4 B（E=256→3204 B，E=4096→49284 B 逼近 64 KiB）；v2 SMEM=(round_up(E,32)+32)*4 B（E=256→1152 B）；Blelloch 2*log2(scan_size) 次 __syncthreads（E=256→16）vs 两级 warp scan 2-3 次。vLLM batched/通用 BlockScan 1024 线程；mcPytorch computeDigitCumSum 用 BlockScan<uint32_t,256> 每行直方图前缀；scan_dim 走 cub inclusive_scan。
- id: mcfi-indptr-plans
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcflashinfer-scheduler
  - mcflashinfer-scheduler-mla
  - mcflashinfer-prefill
  - mcflashinfer-mla-xc1500
  - mcflashinfer-mla-xc1000
  - mcflashinfer-cascade
  note: McFlashInfer 的 indptr 前缀均在 host planner 计算：Preflight/PrefillSplitQOKVIndptr 累积 merge_indptr 与 o_indptr；MLA planner 对 cluster 累积 work_indptr（max_total_num_works=32768）；device kernel 只做查表区间 [work_indptr[blockIdx.y], work_indptr[blockIdx.y+1]) 并读 q_indptr/kv_indptr/partial_indptr；split-KV 用 merge_indptr 驱动 VariableLengthMergeStates/AttentionSum（persistent grid=num_sms*blocks_per_sm，SMEM=4*bdy*head_dim*sizeof+num_threads*4 B）。
- id: affine-scan-ssm-and-conv
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-selective-scan
  - vllm-selective-scan-header
  - sglang-causal-conv
  - gpubenchmark-thomas
  - gpubenchmark-fft
  note: SSM 递推 h_t=a_t*h_{t-1}+b_t 的 (a,b) 在 (a2a1,a2b1+b2) 下结合，float2 BlockScan 直接扫递推；vLLM selective_scan 按 seqlen 选 (64,4)/(64,8)/(64,16)/(128,16)，kMinBlocks=5/3，kSmemSize+2048 B（MAX_DSTATE=256），>=48 KiB opt-in；跨 chunk 状态在 smem_running_prefix。sglang causal_conv1d 跨 chunk 仅依赖前 kWidth-1 输入，用 SMEM 环形 exchange；kChunkSize=kNThreads*kNElts（bf16 8/16-bit? kNElts=8），kSmemExchangeSize=kNThreads*kNBytes*kNElts。gpuBenchmark cuThomasBatch 行内串行消元是反例；fft1D_512 的 8x8x8 蝶形+SMEM padding 是正例。
- id: linear-attention-gdn-kda
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-chunk-gated
  - mcoplib-chunk-plan
  - mcoplib-chunk-kernel
  - mcoplib-chunk-launch
  - mcoplib-chunk-dispatch
  - mcoplib-triton-chunk
  - mcoplib-triton-chunk-dispatch
  - mcoplib-triton-kda
  - mcoplib-kda-test
  - sglang-fla-recurrent
  - sglang-fla-wy
  - sglang-fla-chunk-intra
  - sglang-fla-cumsum
  - vllm-kda
  - vllm-kda-bindings
  - vllm-build
  note: 'GDN chunk scan 以分块关联状态 h（K=V=128、BT=64）串行跨 chunk，chunk 内/块间用矩阵乘投影；mcoplib native 以 kC500DeviceImage=(__MACA_ARCH__==1000||1008) 决定 C500 BV32 half-W panel（仅 Ragged&&StateBf16），ChunkPlan 把 cu_seqlens 转 chunk_offsets 前缀；Triton 侧 C500 ticket BV=(16,4)/(32,4)/(32,2)，H=12 packed 在 C500 用 K=128 BV=32 而 C600-U 回退 BV=64；KDA 更新仅 is_supported_xcore∈{xcore1000,xcore1008}，xcore1600 走既有 recurrent；vLLM fused_kda_decode 受 VLLM_ENABLE_FUSED_KDA_DECODE 且未列入 VLLM_STABLE_EXT_SRC，含原始 cp.async.cg 与 32-bit warp_reduce_sum。'
- id: scan-pitfalls-and-gates
  kind: code
  section: Trick 五问速记
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcflashinfer-cascade
  - vllm-selective-scan
  - mcoplib-chunk-dispatch
  - mcoplib-triton-chunk-dispatch
  - mcoplib-triton-kda
  - mcoplib-kda-test
  - vllm-kda
  - sglang-moe-align
  - vllm-moe-align
  - mcpytorch-scan-utils
  note: 浮点 scan/状态递推非结合，chunk/tile 划分改变末位；CUB BlockScan 在 wave64 上的 warp 划分未验证；>=48 KiB 动态 SMEM 必须 opt-in；atomic 直方图使 expert 内顺序非确定；C500/C600-U 调参相反且新 xcore 默认落通用路径；xcore1008 测试注明未硬件验证；vLLM KDA 文件默认不编入且 32-bit mask 在 wave64 有半 wave 风险。
gaps:
- 所有 scan/线性注意力路径均无 C500/C550/C600-U 实机数值或带宽复测；chunk 划分/归约顺序导致的逐位差异需模型级验证。
- CUB BlockScan/BlockLoad 的 TempStorage 字节数不在仓内，SMEM 方程仅给出显式项；cub 在 MACA wave64 下按 32-lane 还是 64-lane 划分需实测。
- mcoplib native chunk_gated_delta_rule 与 Triton 分发在 xcore1500/1600/1610 上的可编译性与数值一致性未验证；xcore1008 device binary 未硬件验证（测试自述）。
- vLLM fused_kda_decode 既受宏门控又未列 CMake，是否在任何构建配置下启用需确认；其 cp.async.cg 与 32-bit masked warp_reduce_sum 语义需审计。
- McFlashInfer host planner 的 indptr 前缀在 batch 极大时是否上溢/超 max_total_num_works=32768 未验证；cuda graph 下 padded_batch_size 行为需实机确认。
---
# MACA Scan 类流水线：前缀和、分段扫描与线性注意力 GDN/KDA/Mamba

## 核心结论与范围

本卡合并 `sglang@1c1ca8ba`、`vLLM-metax@2b99eff7`、`mcPytorch@eda08b2f`、`mcoplib@39511c53`、`McFlashInfer@4d23f89f` 与 `gpuBenchmark@c036397f` 的 scan（前缀和/分段扫描/状态递推）类证据：MoE 对齐的直方图与前缀和、`cu_seqlens`/indptr 元数据、Mamba/SSM 选择性扫描、causal convolution 的跨 chunk 状态携带，以及 GDN/KDA 线性注意力的分块关联状态递推。基础硬件与寄存器口径沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)；跨芯片宏/陷阱见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；reduce 类见 [maca-reduce-norm-softmax-topk-collectives](maca-reduce-norm-softmax-topk-collectives.md)；Attention/MLA 调度见 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)。

- **两类“扫描”必须分开看**：整数计数前缀和（MoE 对齐、indptr 表）在结合幺半群 `(int,+)` 上做并行 scan，结果精确；浮点仿射递推（SSM、线性注意力状态）在 `(a2,b2)∘(a1,b1)=(a2a1, a2b1+b2)` 上做 scan，数学等价但浮点非结合，chunk/tile 划分改变末位结果。
- **前缀和在 host 还是 device**：sglang/vLLM/mcoplib 的 MoE 对齐在 device 上用 Blelloch、两级 warp scan 或 `cub::BlockScan::ExclusiveSum`；McFlashInfer 的 `merge_indptr/o_indptr/work_indptr` 由 host planner 做累积和，device 只做 `indptr[blockIdx.y]..indptr[blockIdx.y+1]` 的区间查表与持久化归并（`McFlashInfer/include/flashinfer/attention/scheduler.cuh:491-590,1268-1295`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:65-85`）。
- **`cu_seqlens` 的角色**：varlen 场景下 `cu_seqlens[i_n+1]-cu_seqlens[i_n]` 直接给出序列长度，host 预计算，无 device 并行 scan 构造步骤；GDN 的 `chunk_offsets` 是 `ceil(len/64)` 的前缀和，由 host `build_chunk_plan` 生成并缓存（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:170-215`）；vLLM APC 模式用 `cu_chunk_seqlen`/`last_chunk_indices` 查表划 chunk 边界（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:173-211`）。
- **Mamba/SSM**：`h_t = a_t h_{t-1} + b_t u_t` 的 `(a,b)` 对用 `float2` 表示，vLLM `selective_scan_fwd` 直接调用 `cub::BlockScan<float2,...>::InclusiveScan` 配合 `SSMScanPrefixCallbackOp` 与 `smem_running_prefix` 跨 chunk 携带状态（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:280-330,393-437`）。
- **线性注意力 GDN/KDA**：GDN chunk 状态 `h` 大小为 `V×K=128×128`，在寄存器中维护，按 `BT=64` token 分块；chunk 内做 WY 表示与 triangular solve，块间串行更新状态。mcoplib native kernel 的 `kC500DeviceImage` 只在 `__MACA_ARCH__==1000||1008` 为真，决定 C500 的 BV32 half-W panel 路径（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-100,897-945`）。KDA 特化同样只对 `xcore1000/xcore1008` 白名单开放，`xcore1600` 明确走既有 recurrent kernel（`mcoplib/unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py:12-120`）。
- **默认未生效/未验证路径**：vLLM `fused_kda_decode_kernel.cu` 受 `VLLM_ENABLE_FUSED_KDA_DECODE` 宏门控且未列入 `VLLM_STABLE_EXT_SRC`（`vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-572`；`vLLM-metax/CMakeLists.txt:210-240`）；mcoplib 的 `xcore1008` device binary 测试自述未硬件验证。

## 数学结构与 Shape-Regime 切换表

### 代数结构与不变量

1. **整数前缀和幺半群**：`(Z, +)` 满足结合律与单位元 0；Blelloch up-sweep/down-sweep 用 `2·log2(N)` 层树形归约；两级 warp scan 把块内 scan 分解为 `warp_scan(每 warp 32 逻辑 lane) + warp_sums 汇总 + 回加`，结果相同（`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:124-217`）。
2. **MoE 对齐的单调修补**：先 `padded_e = ceil(count_e/block_size)*block_size`，再 `off_e=Σ_{j<e} padded_j`；因为 `padded_e` 是 `count_e` 的单调函数，`off_e` 仍单调，故可按 `off_e/block_size` 二分填 `expert_ids`（`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:88-118,219-238`；`vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:141-230`）。
3. **有序表上的 lower_bound 等价**：若 `sorted_topk_ids` 已按 expert 排序，则 `lower_bound(e)=#{id<e}`，与直方图前缀和等价；`moe_permute_prepare` 用它对每个 expert 取 `expert_offsets`，0 atomic、0 SMEM、0 同步（`sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:37-83`）。
4. **二进制前缀扫描**：mcPytorch `inclusiveBinaryPrefixScan` 用 `WARP_BALLOT(in)` 与 `getLaneMaskLe()` 求 warp 内排名，`__popc`/MACA 的 `__popcll` 求 warp carry，再经 `smem[warp]` 跨 warp 累加；`exclusiveBinaryPrefixScan` 减去 `in` 并输出 carry（`mcPytorch/aten/src/ATen/cuda/ScanUtils.cuh:12-78`）。TensorTopK 用它把满足 `>` 阈值的位置紧凑写入结果（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:95-163`）。
5. **仿射递推的结合复合**：SSM 与线性注意力状态更新都可写成 `(a_t, b_t)` 的仿射变换；复合 `(a2,b2)∘(a1,b1)=(a2a1, a2b1+b2)` 满足结合律，故可用 scan 并行化；vLLM 的 `scan_t=float2` 正是 `(a,b)`，`thread_data[i]=make_float2(exp2f(delta*A), B*delta_u)`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:287-325`；`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:108-112`）。
6. **有限记忆状态携带**：causal conv 的跨 chunk 依赖仅前 `kWidth-1` 个输入（宽度 2/3/4），故可用 SMEM 环形交换 `smem_exchange` 把上一 chunk 尾元素交给下一 chunk 头，不必重读 global（`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:215-262`）。
7. **GDN chunk 递推的块内/块间分解**：chunk 内用 WY 表示把 `u,w` 变成 `A@(βv)`、`A@(βk)`，并在块内做下三角求解；块间 `h` 递推通过 `h_new = decay*h + k^T ⊗ v_new` 形式串行推进；`chunk_local_cumsum` 在 chunk 内求 gate 前缀和实现对 decay 的累积（`sglang/python/sglang/kernels/ops/attention/fla/wy_fast.py:22-112`；`sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:29-370`；`sglang/python/sglang/kernels/ops/attention/fla/cumsum.py:20-100`；`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:487-620`）。

### MoE 对齐前缀和的 Shape-Regime 切换表

| 实现 / Regime | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| sglang `moe_align_block_size_kernel` v1（E≤1024） | 延迟/同步 | `block=1024`（16 物理 wave），`grid=2`（block1 向量填哨兵 `sorted_token_ids`，block0 算对齐）；动态 SMEM `(E+(E+1)+scan_size+32)·4 B`，`scan_size=round_up_pow2(E)` | `shared_counts[E]` atomicAdd → Blelloch exclusive scan（`for d=scan_size/2..1` up-sweep + down-sweep，每级 `__syncthreads`）；或两级 warp scan（`warp::inclusive_sum<32>`+warp_sums+回加） | `small_batch=(numel<1024 && E<=64)`；`E<=1024` v1；否则 v2（`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:56-238,480-518`） |
| sglang `moe_align_block_size_kernel_v2`（E>1024） | 延迟 | `block=1024`，`grid=2`；`padded=round_up(E,32)`；SMEM `(padded+32)·4 B`；每线程 `EXPERTS_PER_THREAD` 个槽 | 每线程本地 exclusive scan + `warp::inclusive_sum<32>` + 跨 warp 前缀；无 Blelloch/无 cub | `padded<=2048→EPT=2；<=4096→4；else 8`（`:322-452,531-558`） |
| sglang `moe_align_block_size_small_batch_expert_kernel` | 延迟（单 block） | `block=fill_threads(256)+num_thread`，`grid=1`；SMEM `((num_thread+1)*E+(E+1))*4 B` | 每线程维护 E 个计数器（行间前缀）+ 串行 `cumsum[i]=cumsum[i-1]+pad(tokens[i-1])` | host small_batch 分支（`:241-320,483-501`） |
| sglang `moe_permute_prepare_kernel` | 带宽 | `threads=256`（host `:109`）；`grid=max(1,ceil(max(numel,E+1)/256))` | 每 expert 一次 `lower_bound(sorted_topk_ids,numel,e)`，EP 时先减 `neg_count=lower_bound(...,0)`；另一循环写 `src2dst[reorder_ids[i]]=i-neg_count` | 输入必须已排序（`moe_permute_prepare.cu:37-83`） |
| vLLM `batched_moe_align_block_size` | 延迟 | `num_threads=1024`，`num_blocks=1`；`cub::BlockScan<int32_t,1024>::ExclusiveSum` | 前缀后按 `num_groups`/`threads_per_batch` 分组写 `sorted_ids`/`block_ids`；`cooperative_writes` 模板 | `vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:27-117` |
| vLLM `_moe_align_block_size`（通用） | 延迟 | `block=1024`（`BlockScan<int32_t,1024>`）；`shared_counts` 外部分配；`CEILDIV(count,block_size)*block_size` | 按 `experts_per_warp` 分片计数；`ExclusiveSum` 得 `cumsum`；按区间写 `expert_ids`，余位填 inactive | `:141-230` |
| vLLM `_moe_align_block_size_small_batch_expert` | 延迟 | `cumsum`+`tokens_cnts` 在 shared；`tokens_cnts[tid*E+expert]` | 行前缀累加 + 串行 cumsum，与 sglang 小批量同构 | `:232-337` |
| mcoplib `moe_scatter_dynamic_quant` | 带宽/延迟 | `WarpInclusiveScan64/8`（`__shfl_up_sync`，掩码 `0xffffffffffffffffULL`）；`BlockScan<int,BLOCK_SIZE,BLOCK_SCAN_WARP_SCANS>::ExclusiveSum` | 每 expert 一 block，按 token 扫描是否选中，`local_offset` 写 `scatter_tokens_offset`；`stable_scatter_offset` 同样用 BlockScan 保序 | `mcoplib/op/moe_scatter_dynamic_quant.cu:15-31,145-190,685-720` |
| mcPytorch TensorTopK 通用 | 延迟/带宽 | `gatherTopK_opt` block≤1024；`__shared__ int smem[64]`（MACA 分支 256 B） | Radix-select 找阈值 + 两轮 `exclusiveBinaryPrefixScan` 紧凑写出 topK/indices | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:32-163` |
| mcPytorch `computeDigitCumSum` | 带宽 | 每 slice 一个 block，`RADIX_DIGITS` 线程；`cub::BlockScan<uint32_t,RADIX_DIGITS>::InclusiveSum` | 每行累加多 block 的 digit 直方图后做 inclusive sum，`digit_cum_sum[tidx]` 供 `computeBlockwiseWithinKCounts` 判定阈值桶 | `mcPytorch/aten/src/ATen/native/cuda/TensorTopK.cu:347-445` |
| mcPytorch `scan_dim` / Cumsum | 带宽 | 逐行或一维路径；`cub::inclusive_scan` 或 `tensor_kernel_scan_innermost_dim` | 非确定性告警：确定性模式下用 `inclusive_deterministic_scan`，否则普通 scan 并 `alertNotDeterministic("cumsum_cuda_kernel")` | `mcPytorch/aten/src/ATen/native/cuda/ScanUtils.cuh:440-480` |
| McFlashInfer host indptr 前缀 | 元数据/延迟 | host `std::vector<IdType>` 累积；device 只查表 | `PrefillSplitQOKVIndptr` 累积 `merge_indptr`/`o_indptr`；`PrefillPlanSM90Info` 累积 `work_indptr`（max 32768） | `McFlashInfer/include/flashinfer/attention/scheduler.cuh:491-590,1268-1295` |

### Mamba / SSM / Conv / 线性注意力的 Shape-Regime 切换表

| 实现 / Regime | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| vLLM `selective_scan_fwd` cache 模式 | 带宽 | `kNThreads=64`（1 物理 wave），`kNItems=16`，`kNRows=1` | 每 chunk 做 `BlockScan<float2,64,BLOCK_SCAN_WARP_SCANS>::InclusiveScan`，`SSMScanPrefixCallbackOp` 携带 running prefix | `cache_enabled && block_size==1024`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:424-426`） |
| `seqlen ≤ 256` | 延迟 | `(64,4)`；`kMinBlocks=5` | 同上，`kNItems` 小减少寄存器 | `:427-428` |
| `256 < seqlen ≤ 512` | 延迟/带宽 | `(64,8)`；`kMinBlocks=5` | 同上 | `:429-430` |
| `512 < seqlen ≤ 1024` | 带宽 | `(64,16)`；`kMinBlocks=5` | 同上 | `:431-432` |
| `seqlen > 1024` | 带宽 | `(128,16)`（2 物理 wave）；`kMinBlocks=3` | block=128，更多寄存器/occupancy 权衡 | `:433-436` |
| 变长/APC | 带宽+元数据 | `cu_chunk_seqlen`/`last_chunk_indices` 驱动 chunk；`kBucket` 档同上 | `first_chunk_idx=(batch_id==0)?0:last_chunk_indices[batch_id-1]+1`；`n_chunks=last_chunk_idx-first_chunk_idx+1`；chunk 循环内 `__syncthreads` 分隔 load/scan/store | `:162-215,206-391` |
| sglang `causal_conv1d_fwd`（depthwise conv，非递推 scan） | 带宽/延迟 | `kNThreads=128`（2 物理 wave），`kWidth∈{2,3,4}`，`kNElts=8`(bf16)/`4`(fp32)，`kChunkSize=kNThreads*kNElts` | chunk 循环；`smem_exchange` 环形换位：`x_vals_load[0]=smem_exchange[tidx>0?tidx-1:kNThreads-1]`；尾部把最后 `kWidth-1` tap 写回 `conv_states` | `is_vec_load=(seqlen%kNElts==0 && !varlen)` 选 vec/non-vec traits；width switch（`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:135-163,164-412`） |
| vLLM `selective_scan_fwd` varlen | 带宽 | `scan_t=float2`；`MAX_DSTATE=256` | `cu_chunk_seqlen[first_chunk_idx+chunk+1]-cu_chunk_seqlen[...]` 给出 chunk_tokens；`kVarlen` 关闭 `kIsEvenLen/kDirectIO` | `:188-211,401` |
| vLLM `fused_kda_decode`（KDA decode，6-step） | 延迟/带宽 | `kThreads=256`（8 逻辑 warp=4 物理 wave）；`kDimK=kDimV=128`，`kChunkV=32`，`kNumChunks=4`；`s_state[2][32][128]` fp32 | 双缓冲预取 state chunk；`cp.async.cg.shared.global` 原始 PTX（无 `USE_MACA` 适配）；`warp_reduce_sum` 用 `0xffffffffu` 32-bit mask；编译门控 `VLLM_ENABLE_FUSED_KDA_DECODE` | 文件未列 `VLLM_STABLE_EXT_SRC`（`vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:70-170`；`torch_bindings.cpp:565-572`；`CMakeLists.txt:210-240`） |
| sglang FLA GDN decode `fused_recurrent_gated_delta_rule_fwd_kernel` | 延迟（state 带宽/寄存器） | `BK=next_pow2(K)`，`BV=min(next_pow2(V),32)`，`num_warps=1`，`num_stages=3`；grid `NK×NV×N·HV`；`b_h[BV,BK]` fp32 寄存器 | 每 token：`b_h*=exp(g)`（KDA 为逐 K `b_gk`）；`b_v-=Σ(b_h·b_k)`；`b_v*=beta`；`b_h+=b_v⊗b_k`；`b_o=Σ(b_h·b_q)` | `IS_VARLEN=cu_seqlens is not None`（`sglang/python/sglang/kernels/ops/attention/fla/fused_recurrent.py:15-180`） |
| sglang FLA chunk prefill（WY + intra） | 算力/带宽 | chunk `BT`；WY 中 `A` 为 `BT×BT`；`recompute_w_u_fwd_kernel` 做 `u=A@(βv)`、`w=A@(βk)`（`allow_tf32=False`） | `exp(g)` 门控；`chunk_kda_fwd_kernel_inter_solve_fused` 融合 4 段 `BC` 子块下三角 solve（`i_tc0..3`，`m_Akk_diag=o_i[:,None]>o_i[None,:]`） | `sglang/python/sglang/kernels/ops/attention/fla/wy_fast.py:22-112`；`chunk_intra.py:29-370` |
| sglang FLA `chunk_local_cumsum` | 延迟 | 每 `(chunk, head)` 一个 Triton program；`b_s` 长度 `BT`，`tl.cumsum(axis=0)`；`BS∈{32,64}` | 可选 `REVERSE`：`b_o=-b_o+b_z+b_s`；`HAS_SCALE` 乘 scale；varlen 用 `chunk_indices`+`cu_seqlens` | `sglang/python/sglang/kernels/ops/attention/fla/cumsum.py:20-100` |
| mcoplib `chunk_gated_delta_rule_fwd_h_native` | 带宽/算力 | `K=V=128`，`BT=64`，`Bv=64` 默认（或 C500 BV32/BV16）；`kThreads=256`（BV16 用 128）；状态寄存器驻留 | 每序列按 `chunk_offsets` 循环，`process_chunk_native<FullChunk,...>` 处理完整 chunk，尾 chunk 单独处理；`state_bf16` 复用为 K tile；C500 BV32 half-W panel | `kC500DeviceImage=(__MACA_ARCH__==1000||1008)`；`resolved_block_v=64 if K==128&&V==128 else 32`；`cu_seqlens` 需 `B==1`（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-100,487-620,897-1060,1320-1420`） |
| mcoplib `triton_sglang_chunk_delta_h` | 带宽/算力 | `CHUNK_SIZE=64`；C500 ticket `(block_v,num_warps)=(16,4)/(32,4)/(32,2)`；H=12 packed 用 `BV=32` 融合 K=128 | `_get_maca_arch` 查询 `mcExtDeviceGetAttribute` 6/7 返回 `xcoreNNNN`；仅 `xcore1000/xcore1008` 应用 ticket；H=12 paired path 用 `_is_metax_c500` 设备名判定，C600-U 走通用 `BV=64`（注释称相反性能） | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:34-64,820-900` |
| mcoplib `triton_fused_sigmoid_gating_delta_rule_update_xcore1000` | 延迟（state 更新） | `glm53_flash_recurrent_kernel`：6-step KDA update，state `[BV,128]` fp32；`N2` 特化 `BV=32`；grid `(128,4)` | `is_supported_xcore(device) in {"xcore1000","xcore1008"}`；`get_xcore_arch` 失败关闭；非白名单返回 `None` | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:16-105`；`unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py:12-120` |
| McFlashInfer split-KV 归并 | 带宽 | `VariableLengthMergeStates` persistent grid=`num_sms*blocks_per_sm`，128 线程/block，`vec_size=max(16/sizeof,HEAD_DIM/32)` | `indptr` 每个输出 token 给出该 token 的 partial 区间；kernel 读 `[indptr[start], indptr[start+1])` 合并；SMEM `4*bdy*head_dim*sizeof+128*4 B` | `McFlashInfer/include/flashinfer/attention/prefill.cuh:523-546,627-649`；`cascade.cuh:649-670` |
| McFlashInfer MLA persistent | 延迟 | `work_indptr` 静态区间；MLA xcore1500/xcore1000 均有 `blockIdx.y` 范围循环 | `for work_idx=work_indptr[blockIdx.y]; work_idx<work_indptr[blockIdx.y+1]; ++work_idx`；每 work 读 `q_indptr/kv_indptr/partial_indptr` | `McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:65-85`；`mla_kernels_xcore1000.cuh:48-80` |
| gpuBenchmark `cuThomasBatch`（负例） | 串行依赖 | 每线程沿行前向消元/回代，行内依赖 `i-BATCHCOUNT` | 并行只在 batch 维；行内不可直接 scan，需要 cyclic reduction 或分块 scan（未实现） | `gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:70-96` |
| gpuBenchmark `fft1D_512`（正例） | 延迟/SMEM | `512=8×8×8`，`block=64`（1 wave），每线程 8 complex；`smem[8*8*9]`=576 floats=2304 B | radix-8 蝶形 + 两次 SMEM 转置（步长 66/72 padding 抗 bank 冲突）；twiddle 现算 | `gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:17-60` |

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（显式展开）

- **sglang MoE align v1**：`SMEM = (E + (E+1) + scan_size + 32) × 4 B`，`scan_size=round_up_pow2(E)`。`E=256` → `(256+257+256+32)×4 = 801×4 = 3204 B`；`E=1024` → `(1024+1025+1024+32)×4 = 3105×4 = 12420 B`；`E=4096` → `(4096+4097+4096+32)×4 = 12321×4 = 49284 B`（<64 KiB，但每 AP 仅 1 block）。`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:88-160,504-520`。
- **sglang MoE align v2**：`SMEM = (round_up(E,32) + 32) × 4 B`；`E=256` → `(256+32)×4 = 1152 B`；无 `scan_buf[scan_size]`。`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:322-452,531-546`。
- **sglang small_batch**：`SMEM = ((num_thread+1)×E + (E+1)) × 4 B`，`num_thread=max(E,32)`；`E=64` → `(65×64+65)×4 = (4160+65)×4 = 16900 B`（约 16.5 KiB）。`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:241-320,483-501`。
- **vLLM `batched_moe_align_block_size`**：`SMEM = cub::BlockScan<int32_t,1024>::TempStorage + (cooperative_writes ? 3×1024×4 B : 0)`；`cooperative_writes` 时额外 `batch_cumsum/valid_tokens/batch_num_blocks` 各 4 KiB，合计 12 KiB + BlockScan 临时区。`vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:27-117`。
- **vLLM `_moe_align_block_size`**：`SMEM = cub::BlockScan<int32_t,1024>::TempStorage + shared_counts[padded_num_experts]×4 B`（`shared_counts` 由 host 外部分配，见 launcher）。`vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:141-230`。
- **vLLM `selective_scan_fwd`**：`kSmemSize = kSmemIOSize + sizeof(cub::BlockScan<float2, kNThreads, BLOCK_SCAN_WARP_SCANS>::TempStorage)`；`kSmemIOSize` 取 `BlockLoad/BlockLoadVec/2×BlockLoadWeight/.../BlockStore` 临时区最大值；另加跨 chunk 状态 `kNRows × MAX_DSTATE × sizeof(float2) = 1 × 256 × 8 = 2048 B`。host 在 `kSmemSize+2048 B >= 48×1024` 时调用 `cudaFuncSetAttribute(..., MaxDynamicSharedMemorySize, ...)`。`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:19-67,405-418`。
- **sglang `causal_conv1d_fwd`**：`kSmemExchangeSize = kNThreads × kNBytes × kNElts`；bf16（`kNBytes=2`）、`kNThreads=128`、`kNElts=8` → `128×2×8 = 2048 B`；`kSmemIOSize = kIsVecLoad ? 0 : max(BlockLoad/BlockStore TempStorage)`；合计 `kSmemSize=kSmemIOSize+kSmemExchangeSize < 48 KiB`（host static_assert）。`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:135-163,376-393`。
- **mcoplib `chunk_gated_delta_rule_fwd_h_native`**（`Bv=64`, `kK=128`, `kBT=64`, `kKStride=132`, `kResStride=68`）：
  - `state_bf16`：`max(Bv×kKStride, kBT×kKStride) × 2 B = 64×132×2 = 16896 B`（BV16 时 K tile 用密集 stride：`max(16×132,64×128)×2 = 64×128×2 = 16384 B`）；
  - `residual_panel`：`Bv×kResStride×2 = 64×68×2 = 8704 B`；
  - `w_panel`：`(half ? 32 : 64) × kKStride × 2 = 64×132×2 = 16896 B`（C500 BV32 half-W 时减半 32×132×2=8448 B）；
  - `decay_panel[128]` float = 512 B；
  - 合计默认约 `16896+8704+16896+512 = 43008 B ≈ 42 KiB`；C500 half-W 时约 `16896+8704+8448+512 = 34560 B ≈ 33.75 KiB`。`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:70-100,925-940`。
- **McFlashInfer `VariableLengthMergeStates`**：`SMEM = num_smem_stages × bdy × head_dim × sizeof(DTypeIn) + num_threads × 4 B`，`num_threads=128`，`num_smem_stages=4`；`head_dim=128`、bf16 → `4×bdy×128×2 + 512 = 1024·bdy + 512 B`；`bdx=HEAD_DIM/vec_size`、`bdy=128/bdx`。`McFlashInfer/include/flashinfer/attention/cascade.cuh:649-670`。
- **寄存器预算**：
  - vLLM `selective_scan_fwd` 每线程持有 `u_vals/delta_vals_load/.../thread_data` 的 `kNItems`（4/8/16）元素，128 线程档 `(128,16)` 时 `kMinBlocks=3`、64 线程档 `kMinBlocks=5`，通过 `__launch_bounds__` 限制寄存器保 occupancy；`B/C` 变量与状态为 `float2` scan 对。
  - mcoplib chunk native 的 `state_reg` 以 `NativeF32x4` 组织（Bv=64 时 `[2][2][2]` × 4 分量 = 32 fp32/线程量级），状态寄存器驻留而非 shared；BV16 用 128 线程、BV32/BV64 用 256 线程（`static_assert` 强制），`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:897-925`。
  - **StaticActiveWarp** 口径：`min(floor(2048/MTREG_used), floor(800/STREG_used))`（每 PEU，继承 [c500](../../../metax/hardware/guides/c500.md)）；64/128 线程 block 分别只占 1/2 物理 wave（wave=64），小 block 的高 occupancy 依赖每 AP 可驻留多个 block。

### 单轮迭代时序（ASCII）

**MoE align v1 两级 warp 路径（block=1024 = 16 物理 wave；E=256, scan_size=256）**

```
phase:   hist(atomicAdd)   local scan           warp scan(32)       warp0 汇总        回加+写 prefix/expert_ids
cycle: |<------------->| |<------------>| |<--------------->| |<------------>| |<-------------------------->|
sync:                   s0               s1                  s2               s3
SMEM: shared_counts[256] | prefix[257] | scan_buf[256] | warp_sums[32]   (总计 3204 B)
关键路径: atomic 冲突 → 2×log2(scan_size)=16 barrier (Blelloch) 或 2–3 barrier + 2×5 shfl (两级 warp)
```

**vLLM `selective_scan_fwd` 单 chunk（`kNThreads=64, kNItems=16`，1 物理 wave/block）**

```
chunk k:
  [__syncthreads]
  [load u/delta/B/C (BlockLoad)] ─► [(a,b)=make_float2(exp2f(delta*A), B*delta_u)]
        ─► [cub BlockScan<float2,64,BLOCK_SCAN_WARP_SCANS>::InclusiveScan
             + SSMScanPrefixCallbackOp(running_prefix)]
        ─► [y_t = C·prefix + D·u] ─► [BlockStore out[,z]] ─► [__syncthreads]
  smem_running_prefix[state_idx] ← prefix_op.running_prefix  (2048 B 状态区)
chunk k+1: 读同一 smem_running_prefix，重复；chunk 间串行依赖，多 (batch,dim) block 并行填满 AP
```

**GDN chunk native（每 `(seq, head, v_tile)` 一个 block，按 chunk 串行）**

```
for chunk in plan.total_chunks (chunk_offsets 前缀表切分):
  state_reg (fp32, 寄存器) ──► pack 为 state_bf16 (bf16 snapshot, SMEM)
  load w_panel (同步 16B copy, 无 cp.async 重叠)
  __syncthreads
  store h[chunk] (bf16, 16B 对齐写)
  投影 + MMA → 残差/更新 state_reg
  __syncthreads (下一 chunk 复用 SMEM 前)
末 chunk: 从 state_reg 直接写最终 state；pool/sentinel 由 state_indices 处理
```

- **跨 chunk 串行 vs 批并行**：SSM/GDN/KDA 的 state 递推在 chunk 间是 Markov 依赖，单 (batch,dim/head) 内串行；并行度来自 batch×dim/head×V-tile。因此小 batch decode 是延迟受限（单链串行 + launch/setup），大 batch/长序列是带宽或算力受限（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:162-215,206-391`）。
- **Slot 2 / GVM-BSM 视角**：纯 scan kernel 不含 MMA，Slot 2 由 VALU 独占；主要瓶颈在 `BlockScan` 的 barrier/shuffle 深度、atomic 直方图冲突、以及 HBM 读写。若与 GEMM 相邻或融合，Slot 2 才与 MMA 共享；GVM/BSM 在途条目沿用基线限制（GVM≤12 安全、13–16 拥堵、≥17 严重；BSM 16 条目且 `sts` 非连续发射）。
- **CUB 在 wave64 上的约束**：`cub::BlockScan<int32_t,1024>` 的内部实现假设 warp 大小与模板/编译期 `WARP_SIZE` 一致；MACA 物理 wave=64 而部分文件仍定义 `WARP_SIZE=32` 或 64 逻辑划分，二者交互未在仓内验证，必须实测（`vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:57-60,192-205`；`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:150-153`）。
- **非确定性**：sglang `count_and_sort_expert_tokens_kernel` 用 `atomicAdd(&cumsum_buffer[expert_id],1)` 分配 expert 内 rank，同一 expert 的 token 顺序随 atomic 调度变化；下游 MoE 排列对顺序不敏感，但逐位复现失败（`sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:41-54`）。mcPytorch `CumsumKernel` 非确定性路径会 `alertNotDeterministic("cumsum_cuda_kernel")`（`mcPytorch/aten/src/ATen/native/cuda/ScanUtils.cuh:440-480`）。

## Trick 五问速记

| Trick（源码定位） | ① 省什么硬件 | ② 代价/风险 | ③ 数学性质 | ④ 何时负优化 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| T1 两级 warp 扫描替代 Blelloch（`sglang moe_align_kernel.cu:124-217,322-452`） | Blelloch 的 `2·log2(scan_size)` 次 `__syncthreads`（E=256→16）降到 2–3 次；v2 无 scan_buf，SMEM 3204→1152 B | `scan_size>blockDim` 时需多轮；逻辑 32-lane warp 与物理 64-lane wave 对齐需确认 | 前缀和结合律 + 两级分解，整数精确无误差 | E 很小时 warp 扫描仍有空 lane；small_batch 另走单 block 串行 | CTA（block 级） |
| T2 atomic 直方图 + 单 block 扫描（`sglang moe_align_kernel.cu:100-118`） | 免跨 block 全局同步，1 block 完成对齐 | 热点 expert 的 shared atomic 冲突；expert 内 token 顺序非确定 | 计数交换律，前提和恢复确定偏移 | numel 极大时单 block 吞吐不足（另起 grid-stride sort kernel） | CTA |
| T3 `lower_bound` 取代计数扫描（`sglang moe_permute_prepare.cu:37-83`） | 0 atomic、0 SMEM、0 同步；每 expert O(log N) | 必须已排序；E 大时 log N 分支开销 | 有序表 `lower_bound(e)=#{id<e}`，与前缀和等价 | 输入未排序不可用；masked 需两趟 | Grid/elementwise |
| T4 `CEILDIV(count,block)*block` 对齐（`sglang moe_align_kernel.cu:88-95`；`vLLM moe_align_sum_kernels.cu:198-208`） | 每 MoE block 只含一个 expert，免 expert_ids 混合块 | padding 浪费；`sorted_ids` 填 `numel` 哨兵 | `padded_e` 单调，前缀和仍单调可二分 | 专家多且 token 稀疏时 padding 占比高 | Grid/布局 |
| T5 CUB `BlockScan`（vLLM align/topk/scan，`moe_align_sum_kernels.cu:57-60`；`persistent_topk.cuh`；`selective_scan_fwd.cu:58-65`） | 复用成熟模板（ExclusiveSum/InclusiveScan/float2 scan）；`BLOCK_SCAN_WARP_SCANS` 省 SMEM | 内部按模板/编译期 warp 假设，MACA wave64 交互未验证；TempStorage 字节数不透明 | 整数加法/仿射复合结合律 | 大规模 E 时 cub 动态 shared 可能超 64 KiB；小 block 下模板开销占比高 | CTA |
| T6 `float2 (a,b)` 仿射 scan 融合 SSM（`vLLM selective_scan_fwd.cu:287-325`） | 串行递推变 block 并行前缀，O(log N) 深度；状态只走寄存器/SMEM | 每 chunk 一次 scan barrier；`(a,b)` 复合 2 mul+1 fma；浮点非结合 | `(a2,b2)∘(a1,b1)=(a2a1,a2b1+b2)` | 极短序列 chunk 少/barrier 占比高；极长序列跨 chunk 串行前缀成瓶颈 | CTA+Thread |
| T7 `smem_running_prefix` 跨 chunk 状态（`selective_scan_fwd.cu:299-325,405`） | 免每 chunk 读写 global state（省 2×状态字节）；2048 B 显式 SMEM | chunk 间串行依赖 + 每 chunk 多次 `__syncthreads` | 状态递推是 Markov，只需前一 chunk 末态 | varlen 短 chunk 时 sync 主导 | CTA |
| T8 causal conv 环形 SMEM exchange（`sglang causal_conv1d.cuh:215-262,376-393`） | 每 chunk 只 load 新 token，前 `kWidth-1` tap 从上一 chunk 尾部取，免重读 global | `smem_exchange` 2048 B + 每 chunk 多次 `__syncthreads` | 卷积窗口有限记忆，跨 chunk 仅依赖前 `kWidth-1` 输入 | 短序列（≤1 chunk）仍付初始化与尾部状态写；`seqlen<kWidth` 走特判 | CTA |
| T9 host 预计算 `merge_indptr/o_indptr/work_indptr`（`McFlashInfer scheduler.cuh:491-590,1268-1295`） | device 免并行 scan/atomic，直接区间查表；persistent grid 工作窃取静态化 | host 端 O(batch/tiles) 前缀；`max_total_num_works=32768` 固定上界 | 累积和给出每个 query/token 的 partial 区间；区间划分与顺序无关 | batch 极大或超 32768 work 时需调整上界；多 rank 同步时 host 开销变显性 | Host planner + Grid |
| T10 `VariableLengthMergeStates` persistent 归并（`McFlashInfer cascade.cuh:649-670`；`prefill.cuh:523-546`） | 4-stage SMEM 流水 + persistent grid=`num_sms*blocks_per_sm`，避免每 token 单独 kernel | SMEM `4*bdy*head_dim*sizeof+128*4 B`；需 `cudaFuncSetAttribute` 放开动态 SMEM | 在线 softmax 两路同态合并（`m=max(m1,m2)`，`l`、`o` 按 `exp(m-m_new)` 加权） | 小 KV chunk/无 split 时不触发；`head_dim` 非支持档走 fallback | Grid/CTA |
| T11 C500/C600-U 分化调参（`mcoplib chunk_gated_delta_rule...:44-50,931-940`；`triton_sglang_chunk_delta_h.py:58-64,832-888`） | C500 用 BV32 half-W/ticket `(16,4)/(32,4)/(32,2)` 提高 wave 与 L1 命中；H=12 packed 用 K=128 融合 | ISA/设备名硬编码白名单；新 xcore 默认落通用 BV=64；C600-U 在 H=12 packed 回退 | 同一算法，仅 tile/launch 不同 → 累加顺序/末位可能不同 | C600-U 上 C500 最优路径反而回退（注释 "opposite performance behavior"）；xcore1500/1600/1610 不在白名单 | Grid（host dispatch） |
| T12 `kC500DeviceImage` 编译期门控（`mcoplib chunk_gated_delta_rule_fwd_h_native.cu:44-50`） | 仅 C500 镜像编译 half-W panel 与 C500 分支，减小其他芯片寄存器/SMEM | `xcore1008` 仅测试路由，自述未硬件验证；非 1000/1008 无该路径 | 无（等价算法路径选择） | 若 xcore1008 行为与 1000 不一致则隐性错误；新 C500 镜像未匹配会退回全 W | 编译期/镜像 |
| T13 GDN/KDA 寄存器状态与 WY 融合（`sglang fla/wy_fast.py:22-112`；`chunk_intra.py:29-370`；`mcoplib chunk_native:487-620`） | state 驻寄存器省 SMEM；WY 融合 `A@(βv)`/`A@(βk)` 与 triangular solve 减少读写 | 寄存器压力（Bv×K fp32）；`BV` 过大溢出/occupancy 降；Triton autotune 多配置会破坏 in-place state | 分块线性注意力：块内下三角 solve + 块间状态递推等价于逐 token 递推 | 短序列/小 batch 时 launch 与同步占比高；BV16 需 128 线程特化；非对齐/大 K 走通用 | 线程/寄存器/CTA |
| T14 `cuThomasBatch` 负例（`gpuBenchmark cuThomasBatch.cu:70-96`） | 无 scan 并行，仅 batch 并行 | 行内串行依赖无法直接映射到前缀 scan；需 cyclic reduction | 三对角消元是线性递推（不可无改写并行） | 行很长时单线程串行瓶颈；应改用分块/cyclic reduction（仓内未实现） | Grid（仅 batch） |
| T15 vLLM `fused_kda_decode` 死代码/门控（`vLLM kimi_k3/fused_kda_decode_kernel.cu:70-170`；`torch_bindings.cpp:565-572`；`CMakeLists.txt:210-240`） | 无（默认不编译） | 原始 `cp.async.cg` 在 MACA 无适配；`warp_reduce_sum` 用 32-bit mask；文件未列 `VLLM_STABLE_EXT_SRC` | KDA 六步更新递推（与 mcoplib KDA 同构） | 打开宏也可能因未编入源而无符号；强行移植需先补 MACA cp.async/wave64 mask | Host build/dispatch |

## 源码证据（固定 HEAD）

- `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`
  - `sglang/python/sglang/kernels/jit/csrc/moe/moe_align_kernel.cu:41-54,56-238,241-320,322-452,454-570`
  - `sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:37-83,109-127`
  - `sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:135-163,164-374,376-412,415-509`
  - `sglang/python/sglang/kernels/ops/attention/fla/fused_recurrent.py:15-125,135-180`
  - `sglang/python/sglang/kernels/ops/attention/fla/wy_fast.py:22-112`
  - `sglang/python/sglang/kernels/ops/attention/fla/chunk_intra.py:29-370`
  - `sglang/python/sglang/kernels/ops/attention/fla/cumsum.py:20-100`
- `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`
  - `vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:19-67,69-391,393-437`
  - `vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:108-112`
  - `vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:27-117,141-230,232-337`
  - `vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:70-170,946-1010`
  - `vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-572,893-905`
  - `vLLM-metax/CMakeLists.txt:210-240`
- `mcPytorch@eda08b2f4982b7009704c3d53bdcacfa402e74cb`
  - `mcPytorch/aten/src/ATen/cuda/ScanUtils.cuh:12-78`
  - `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:32-163`
  - `mcPytorch/aten/src/ATen/native/cuda/TensorTopK.cu:347-445`
  - `mcPytorch/aten/src/ATen/native/cuda/ScanUtils.cuh:440-480`
- `mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de`
  - `mcoplib/op/moe_scatter_dynamic_quant.cu:15-31,145-190,685-720`
  - `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-100,170-215,487-620,897-1060,1320-1560`
  - `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:34-64,820-900`
  - `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:16-105`
  - `mcoplib/unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py:12-120`
- `McFlashInfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006`
  - `McFlashInfer/include/flashinfer/attention/scheduler.cuh:491-590,1268-1295`
  - `McFlashInfer/include/flashinfer/attention/prefill.cuh:523-546,627-649`
  - `McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:65-85`
  - `McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:48-80`
  - `McFlashInfer/include/flashinfer/attention/cascade.cuh:649-670`
- `gpuBenchmark@c036397faf50b02173820f4ceba61771c473c181`
  - `gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:70-96`
  - `gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:17-60`

## 未决问题与验证边界

- 所有 scan/前缀和路径未在固定 HEAD 上做 C500/C550/C600-U 实机基准；SMEM 中的 cub `TempStorage` 大小、CUB 在 wave64 下按 32 还是 64 逻辑 warp 划分均需实测。
- mcoplib GDN native 与 Triton 分发在 xcore1500/1600/1610 上的行为未验证；`xcore1008` 测试自述仅路由验证、未硬件验证；C500/C600-U 相反调参的数值差异需逐位对比。
- vLLM `fused_kda_decode` 默认不编入且带原始 PTX/32-bit masked reduce，若未来开启需先审计 `cp.async.cg` 在 MACA 的语义与 `warp_reduce_sum` 覆盖 64 lane 的正确性。
- McFlashInfer host planner 的 `max_total_num_works=32768` 与 `padded_batch_size` 在极大 batch 或 cuda graph 下的边界行为未验证；`VariableLengthMergeStates` 动态 SMEM 的 `bdy` 值随 head_dim/vec_size 变化，需核对 64 KiB/128 KiB 上限。
- atomic 直方图的 expert 内 token 顺序、浮点 scan 的 chunk 划分顺序与 `rcpf` 近似共同决定逐位结果；确定性与精度对齐需模型级回归。
