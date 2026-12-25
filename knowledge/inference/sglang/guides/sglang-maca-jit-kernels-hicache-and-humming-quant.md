---
type: Guide
title: 'SGLang MACA JIT 内核、HiCache 与 Humming 量化：C600 peer merge、编译器桥与 32-lane 逻辑拷贝组'
description: '固定源码 sglang@1c1ca8ba 的 MACA 适配：C600 四卡 DCP peer merge（Triton _pack/_merge + mxcc 编译的 peer_ready epoch 屏障）、Humming 0.1.12 编译器桥（cucc、ELF 符号解析、TMA/mbarrier/Stream-K 编译期禁用）、SGLang JIT 构建链（is_maca_runtime、cucc 回退、-include sgl_kernel/maca_compat.h、PDL 关闭）、HiCache 32-lane 逻辑拷贝组/128 B group/quota=2 与 page-unified 重排、staged write-back 的 cudaMemcpyBatchAsync 回退、MoE permute prepare 二分定位；status draft，源码核验、未上机实测。'
tags:
- task.lookup
- task.optimization
- task.migration
- topic.operators
- topic.kv_cache
- topic.quantization
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: dcp-merge
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L1-L55
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: dcp-merge-impl
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L56-L169
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: dcp-sync
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu#L1-L24
  locator: python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu
  role: implementation
- key: humming-maca-elf
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L15-L53
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: humming-maca-bridge
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L56-L188
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: humming-maca-tuning
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L191-L200
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: humming-copy
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh#L1-L49
  locator: python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh
  role: implementation
- key: humming-headers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/headers.py#L100-L185
  locator: python/sglang/srt/layers/quantization/humming/headers.py
  role: implementation
- key: humming-launcher
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/launcher.py#L8-L52
  locator: python/sglang/srt/layers/quantization/humming/launcher.py
  role: implementation
- key: jit-common
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/common.py#L66-L67
  locator: python/sglang/kernels/jit/utils/common.py
  role: implementation
- key: jit-arch-flags
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L109-L132
  locator: python/sglang/kernels/jit/utils/arch.py
  role: implementation
- key: jit-arch-pdl
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L172-L176
  locator: python/sglang/kernels/jit/utils/arch.py
  role: implementation
- key: jit-toolchain-home
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L43-L52
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: jit-toolchain-compiler
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L97-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: jit-toolchain-flags
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L160-L219
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: jit-loader
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/loader.py#L104-L190
  locator: python/sglang/kernels/jit/utils/compile/loader.py
  role: implementation
- key: jit-spec
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/spec.py#L40-L94
  locator: python/sglang/kernels/jit/utils/compile/spec.py
  role: implementation
- key: maca-compat
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h#L1-L11
  locator: python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h
  role: header
- key: hicache-group
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L21-L33
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-mem
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L58-L93
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-loadstore
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L105-L181
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-transfer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L261-L302
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-page
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L378-L415
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-host
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L485-L500
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: hicache-pagehost
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L759-L766
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: relayout
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh#L19-L88
  locator: python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh
  role: implementation
- key: relayout-page
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh#L90-L131
  locator: python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh
  role: implementation
- key: staged-batch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh#L11-L62
  locator: python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  role: implementation
- key: staged-fallback
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh#L64-L184
  locator: python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  role: implementation
- key: staged-run
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh#L186-L291
  locator: python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  role: implementation
- key: staged-page
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh#L328-L394
  locator: python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  role: implementation
- key: hicache-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/hicache.py#L20-L31
  locator: python/sglang/kernels/ops/kvcache/hicache.py
  role: implementation
- key: hicache-tma
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/hicache.py#L86-L144
  locator: python/sglang/kernels/ops/kvcache/hicache.py
  role: implementation
- key: hicache-dispatch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/hicache.py#L147-L224
  locator: python/sglang/kernels/ops/kvcache/hicache.py
  role: implementation
- key: moe-cu
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu#L23-L123
  locator: python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu
  role: implementation
- key: moe-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/moe_permute_prepare.py#L14-L77
  locator: python/sglang/kernels/ops/moe/moe_permute_prepare.py
  role: implementation
- key: math-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/math.cuh#L65-L177
  locator: python/sglang/kernels/jit/include/sgl_kernel/math.cuh
  role: header
- key: platform
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/python/sgl_kernel/platform.py#L1-L17
  locator: python/sglang/kernels/aot/python/sgl_kernel/platform.py
  role: implementation
aliases:
- SGLang MACA JIT
- SGLang HiCache relayout
- C600 peer merge
- dcp_peer_merge_maca
- humming maca cucc
- humming quantization
- maca_compat.h
- hicache maca
- moe_permute_prepare
- fast_mod_div_u32_t
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c600-peer-merge
  kind: code
  section: C600 四卡 Peer Merge：Triton pack/merge + mxcc 编译的 peer_ready 屏障
  scope:
    platforms:
    - c600u
  evidence:
  - dcp-merge
  - dcp-merge-impl
  - dcp-sync
  locator: sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  note: 仅 world_size==4、'C600' in device_name、out (b≤64,64,512) bf16、lse (b,64) f32、sink 16 元素时启用；workspace = 1024 B header + 2×stride（stride=round_up(t*2+n*4,256)），最多 8 个 workspace/组且合计 ≤64 MiB；_pack 以 volatile 读 epoch 写下一槽 bf16 out 与 f32 lse，launch_peer_ready 启动 peer_ready<<<1,64>>>（仅 tid 0 工作）以 __threadfence_system 跨卡写 4 个 workspace 的 readiness（偏移 16+rank*32 int），自旋 10,000,000 次；_merge 以 (b,16) grid 合并 4 rank 的 16 个 head 分片，sink 非有限或 lse 非有限分别置 0 权重/跳过；graph capture 中禁止新建 workspace/CPU 集合通信。
- id: humming-compiler-bridge
  kind: code
  section: Humming 0.1.12 编译器桥：cucc、ELF 符号解析与头文件覆写
  scope:
    platforms:
    - c600u
  evidence:
  - humming-maca-elf
  - humming-maca-bridge
  - humming-maca-tuning
  - humming-copy
  - humming-headers
  - humming-launcher
  locator: sglang/python/sglang/srt/layers/quantization/humming/maca.py
  note: 仅 humming 0.1.12 + MetaX 设备；MACA_PATH/tools/cu-bridge/bin/cucc 作为 nvcc 替身；MACACompiler.signature 混入编译器 --version 与 adapter 源码哈希隔离缓存；ELF 符号解析接受 STT_FUNC（info&15==2）与 processor-specific type 10 且有定义符号；check_c600u_dtype 要求 a_dtype=float8e4m3、b_dtype=float4e2m1、c_dtype=bfloat16、use_fused_e8m0_scale，设备名必须为 MetaX C600-U/UL；check_maca_config 断言 num_threads%64==0、cp_async 时 num_stages==2、无 stream_k/tma/mbarrier/warp_spec、multi_cast=1；headers/launcher 把 mbarrier/Stream-K 变编译错误并禁用 TMA/cluster，TMA 描述符被拒绝。
- id: sglang-jit-build-chain
  kind: code
  section: SGLang JIT 构建链：is_maca_runtime、cucc 回退与 maca_compat.h
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - jit-common
  - jit-arch-flags
  - jit-arch-pdl
  - jit-toolchain-home
  - jit-toolchain-compiler
  - jit-toolchain-flags
  - jit-loader
  - jit-spec
  - maca-compat
  - platform
  locator: sglang/python/sglang/kernels/jit/utils/compile/toolchain.py
  note: is_maca_runtime = 'metax' in torch.__version__（AOT platform.py 同判定）；cuda_home 在 MACA 且未设 CUDA_HOME/PATH、PATH 无 nvcc 时返回 $MACA_PATH/tools/cu-bridge；device_compiler_path 在 MACA 且 $CUDA_HOME/bin/nvcc 不存在时落到 bin/cucc；target_flags 生成 -gencode=arch=compute_<maj><min><suf>,code=sm_...；base_cuda_flags 在 MACA 追加 -include sgl_kernel/maca_compat.h（__MACACC__ 下补 __grid_constant__）；base_link_flags 加 -L{MACA_HOME}/lib{,64} -lruntime_cu；is_arch_support_pdl 对 MACA 返回 False；load_jit 以 BuildSpec+ninja 文本算 build_key，锁内二次检查 prebuilt，staging 目录随机名后 commit_build 原子发布。
- id: hicache-transfer-and-quota
  kind: code
  section: HiCache 寄存器传输：32-lane 逻辑拷贝组、128 B group 与 block quota
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - hicache-group
  - hicache-mem
  - hicache-loadstore
  - hicache-transfer
  - hicache-page
  - hicache-host
  - hicache-pagehost
  - hicache-py
  - hicache-tma
  - hicache-dispatch
  locator: sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  note: kCopyGroupThreads=32 为逻辑拷贝组宽度（kernel 不用 shuffle/ballot/barrier/smem）；copy_lanes_per_worker=32/kUnroll；MACA 下 SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1，load_nc/store_nc 退化为普通 *src/*dst 解引用；pick_group_bytes 在 MACA 只接受 128 B group（package=4/8/16 B），非 128 整除的 element_size（如 MLA 576 B 行）不满足 _tiles_across_lanes；DEFAULT_BLOCK_QUOTA=2、GROUP_BYTES=(128,)、block=1024、default unroll（≤512→4，≤1024→2，否则1）；grid=min(ceil(length/workersPerBlock), kBlockQuota)；TMA 需要 capability major≥9 且 env 开启，C600U 报 8.7 故 false。
- id: hicache-staged-writeback-and-moe
  kind: code
  section: HiCache 写回与 MoE permute prepare：staged relayout、memcpy 回退与 lower_bound
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - relayout
  - relayout-page
  - staged-batch
  - staged-fallback
  - staged-run
  - staged-page
  - moe-cu
  - moe-py
  locator: sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  note: hicache_relayout_kernel 每线程 16 B，block=256，grid=ceil(total_vecs/256)，total_vecs=P*page_size*N*(kElementSize/16)，从 k_ptr_src[layer] 的 src_page*page_size+token 读并写 staging（T,N,D）线性顺序；staged 路径随后 try_copy_page_first_pages_batch（需 CUDA_VERSION≥12080、driver≥12080、dlsym cudaMemcpyBatchAsync、首 page ≥128 KiB）否则 copy_page_first_pages_fallback 逐页 cudaMemcpyAsync(DeviceToHost)；page-unified 重排 kernel 以 (page,group,layer,kv,token,vec) 顺序写 staging，blocks=min(ceil(total_vecs/256),65535)；MoE moe_permute_prepare_kernel 每线程对 expert_offsets[e] 做 lower_bound(sorted_topk_ids, numel, e)-neg_count（is_ep 时 neg_count=lower_bound(...,0)），并写 src2dst[reorder_ids[i]]=i-neg_count；host threads=256、blocks=max(1,ceil(max(numel,num_experts+1)/256))。
- id: resource-pitfalls-trick
  kind: code
  section: 资源方程、陷阱与 Trick 五问
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - dcp-merge
  - dcp-merge-impl
  - dcp-sync
  - humming-maca-bridge
  - humming-headers
  - humming-copy
  - hicache-mem
  - hicache-py
  - hicache-tma
  - staged-batch
  - staged-fallback
  - math-cuh
  locator: sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  note: DCP peer merge 仅 C600、4 卡、固定 (b≤64,64,512) 形状与 16 元素 sink；自旋 10,000,000 次超时写 error；graph capture 中不建 workspace；Humming num_threads%64、2 stage、禁 TMA/mbarrier/stream_k；headers 将 __shfl_xor_sync(0xffffffff,...) 改为 ~0ULL+width32（64-lane wave 的完整掩码）；HiCache MACA 仅 128 B group、quota=2（1024 threads=16 waves/block）；staged batch 在 MACA 可能因 CUDA_VERSION<12080 回退逐页；math.cuh 的 fma_f32_bf16/add_f32x2 的 PTX 路径仅 SGL_ARCH_BLACKWELL_OR_GREATER，MACA 走标量回退；fast_mod_div_u32_t 仅 divisor<2^31 / n<2^31 精确。
---

# SGLang MACA JIT 内核、HiCache 与 Humming 量化：C600 peer merge、编译器桥与 32-lane 逻辑拷贝组

## 适用边界与核心结论

本卡覆盖 `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f` 中 `python/sglang/kernels/` 的 MACA 相关实现（JIT 编译链、HiCache 传输/重排、MoE permute prepare、`math.cuh`）以及 `python/sglang/srt/layers/quantization/humming/` 的 Humming 0.1.12 编译器桥。C500/C600-U 的硬件基线见 [c500](../../../metax/hardware/guides/c500.md)；JIT/量化与 vLLM 侧的对照见 [vllm-metax-csrc-quantization-and-kv-cache-kernels](../../vllm/guides/vllm-metax-csrc-quantization-and-kv-cache-kernels.md)。

- **多数 SGLang kernel 以“逻辑 32-lane 组”编写，而 MACA 物理 wave=64**：HiCache `kCopyGroupThreads=32`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:21-33`）、`maca.py` 要求 `num_threads % 64 == 0`（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:173-181`）、Humming headers 把 `__shfl_xor_sync(0xffffffff, val, 4)` 改为 `__shfl_xor_sync(~0ULL, val, 4, 32)`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:180-184`）。这提供了 MACA wave64 需 64-bit 完整掩码 + 显式 width=32 的直接源码依据（与 vLLM 卡中 `VLLM_SHFL_*` 的 32-bit 掩码形成对照）。
- **C600 peer merge 是高度受限的实验路径**：`dcp_peer_merge_maca.py` 文件头注明 “Experimental MACA C600 peer merge; disabled unless explicitly requested.”（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1`），入口硬判 `world_size==4`、`'C600' in device_name`、固定 `(b,64,512)` bf16 + 16 元素 sink（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-138`）。
- **Humming 桥只验证 C600-U/UL 的 W4A8/FP8**：`check_c600u_dtype` 要求 `a_dtype=float8e4m3`、`b_dtype=float4e2m1`、`c_dtype=bfloat16`、`use_fused_e8m0_scale=True`、关闭 f16 accum，且设备名只能是 `MetaX C600-U`/`MetaX C600-UL`（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-170`）。
- **SGLang JIT 在 MACA 上默认走 `cu-bridge/bin/cucc` + `-include sgl_kernel/maca_compat.h`**；PDL 被显式关闭（`is_arch_support_pdl()` 对 MACA 返回 False，`sglang/python/sglang/kernels/jit/utils/arch.py:172-176`）。
- **TMA 与 mbarrier/Stream-K 不是 MACA 可用路径**：HiCache TMA 要求 `capability[0] >= 9` 且 Page 可整除 chunk（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:123-144`）；Humming headers 对 `mbarrier_wait/arrive`、`barrier_acquire/release` 直接 `__attribute__((error(...)))`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:108-127`）。
- 所有结论为固定 HEAD 的源码级（source-reported），未编译或上机测试。

## C600 四卡 Peer Merge：Triton pack/merge + mxcc 编译的 peer_ready 屏障

### Python/Triton 侧协议

| 项 | 行为 | 证据 |
|---|---|---|
| 启用条件 | `world_size==4`、out/输出 dtype 均为 bf16、out.ndim==3、`0 < b <= _MAX_ROWS(64)`、`out.shape[1:]==(64,512)`、lse f32 且 shape==out.shape[:2]、`sink.numel()==16`、设备名含 `'C600'`、out/lse 连续；否则返回 None | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-139` |
| 资源上限 | `_MAX_ROWS=64`、`_MAX_WORKSPACES_PER_GROUP=8`、`_MAX_BYTES_PER_GROUP=64*1024*1024`；每 workspace 申请 `1024 + 2*stride`，`stride = round_up(t*2 + n*4, 256)`，其中 `t=out.numel()`、`n=lse.numel()` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:6-9`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:59-63` |
| Group 一致性 | 先各 rank 独立 `cudaMalloc`（经 `MacaRT`）并 memset 0；用 `dist.all_gather_object` 收集失败串，任一失败则全体释放并抛 `_PeerWorkspaceUnavailable`；随后同步 + CPU group barrier，再 `cudaIpcGetMemHandle`/`cudaIpcOpenMemHandle` 互换 4 个句柄 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:66-86` |
| `_pack` | grid=`ceil(t/1024)`；`base=table[rank]`（int64 指针表）、`ep=volatile load(base)`、`addr=base+1024+((ep+1)%2)*S`；把 bf16 out（t 元素）写到 `addr`、f32 lse（n 元素）写到 `addr+t*2`；越界用谓词屏蔽 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:31-37` |
| 同步 | `notify(table.data_ptr(), rank, error.data_ptr(), stream)` 调 `launch_peer_ready`；随后 `_merge` grid=`(b,16)` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:94-98` |
| `_merge` | 每 program 处理 batch b、head 槽 h∈[0,16)、D=512；`local=table[rank]`、`ep=volatile load(local)`、`slot=ep%2`；`sink=load(SINK+h)`，`bad=(sink!=sink)||(sink==+inf)`；对 i=0..3 读 `table[i]+1024+slot*S` 的 lse 与 value（head 索引 `R*(H//4)+h`）；`m` 为 max(sink/lse)，非有限 lse 置 -inf、非有限 value 置 0；`denom=bad?0:exp(sink-m)` 加上 4 个 `exp(l-m)`；结果 `bad?0:acc/max(denom,1)`；写 `OUT[(b*16+h)*512+d]` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:38-55` |
| mxcc 编译 | `_native_library_path`：源文件 `python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu`，编译器 `/opt/maca/mxgpu_llvm/bin/mxcc`，命令 `mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared <src> -I/opt/maca/include -L/opt/maca/lib -lmcruntime -o peer_sync.so`；`sha256(source + compiler路径)` 前 20 hex 作缓存目录，`flock` 防重复编译，临时文件 `os.replace` 原子发布 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127` |
| Graph capture | 若 `is_current_stream_capturing()` 且 key 尚无 workspace → 返回 None（不在 capture 内分配/CPU collective）；已有 workspace 可复用；非 capture 调用后若 `workspace.error.item()` 非 0 → 抛超时 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:143-169` |
| 关闭 | `close()` 同步 + barrier 后 `mcIpcCloseMemHandle` 关闭非本 rank 的 peer 映射，再 `cudaFree` 本 rank 工作区 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:99-104` |

### `dcp_peer_sync_maca.cu` 的 epoch 双缓冲屏障

```text
workspace layout (byte offsets):
  [0, 1024)            header:
      int32 [0]              epoch (local)
      int32 [16 + rank*32]   第 rank 个 rank 的 readiness 槽（4 ranks，间隔 128 B）
  [1024, 1024+stride)  slot 0 (bf16 out at +0, f32 lse at +t*2)
  [1024+stride, ...)   slot 1
步进（rank r 调用 launch_peer_ready）:
  epoch = local[0] + 1; __threadfence_system()
  for i in 0..3: p = table[i]; p[16 + r*32] = epoch      // 向所有 rank 宣告本 rank 就绪
  local[0] = epoch; __threadfence_system()
  spin (最多 10,000,000 次): 等所有 i 满足 local[16 + i*32] >= epoch
  if 超时: error[0] = epoch
  每轮/退出前后均有 __threadfence_system()
launch: peer_ready<<<1, 64, 0, (mcStream_t)stream>>>(table, rank, error); return mcGetLastError()
```

证据：`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:3-24`。只有 `threadIdx.x==0` 参与，`blockDim.x=64`（1 个物理 wave 的整波启动）；`__threadfence_system()` 保证跨 GPU（IPC 映射）可见性；`error` 为 device int32，由 Python 侧在非 capture 调用后读取并抛异常。`MacaRT` 继承 `CudaRTLibrary`，把 `cuda` 前缀函数映射到 `mc`（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:17-28`），`MacaHandle` 为 10×uint64（80 B）的 IPC 句柄结构。

## Humming 0.1.12 编译器桥：cucc、ELF 符号解析与头文件覆写

### 桥接契约（`humming/maca.py`）

| 阶段 | 规则 | 证据 |
|---|---|---|
| 版本/设备门禁 | `humming.__version__ == '0.1.12'`；`torch.cuda.is_available()` 且设备名包含 `"MetaX"`；否则 RuntimeError | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:109-114` |
| 编译器 | `root = MACA_PATH`（默认 `/opt/maca`）；`compiler = root/'tools/cu-bridge/bin/cucc'`；缺失即报错；`MACA_PATH` 写回 env；`NVCCCompiler._get_env` 返回 `{"binaries": {"nvcc": str(compiler)}}` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:115-137` |
| 缓存签名 | `MACACompiler.signature()` = `"maca-cucc+" + compiler --version + sha256(本目录 *.py/*.cuh 内容)`；缓存键含 adapter 哈希，避免与 NVIDIA 缓存混用 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:139-149` |
| 全局挂钩 | `KernelRuntime._get_compiler = lambda: MACACompiler`；`runtime.get_cubin_kernel_names = get_maca_kernel_candidates`；把 `humming.kernel.process_mxfp4`/`repack_weight` 的 `cbd` 替换为 `MacaDriver(driver)` 代理 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:151-155` |
| `MacaDriver` | 只代理 `cuLaunchKernelEx`：若 `config.numAttrs != 0` 抛 `NotImplementedError`（MACA launch attributes 未移植）；否则转 `driver.cuLaunchKernel(...)`，检查 `CUDA_SUCCESS` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:56-75` |
| repack include 修补 | 读 `<include_dir>/humming/kernel/process.cuh`，要求 `#include <humming/utils/all.cuh>` 恰出现 1 次，替换为 `#include <cassert>\n#include <humming/utils/base.cuh>`（避免 `all.cuh` 拉入 SM90 TMA 指令）；按哈希缓存 overlay，FileLock 保护 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:78-97` |
| dtype 校验 | `check_c600u_dtype`：仅 `dtypes.float8e4m3`（否则 NotImplementedError，注释称支持 W4A8/FP8）；设备名必须 `MetaX C600-U` 或 `MetaX C600-UL`；断言 `b_dtype==float4e2m1`、`c_dtype==bfloat16`、`not use_f16_accum`、`use_fused_e8m0_scale` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-170` |
| 配置校验 | 在原 `check_config` 基础上：`num_threads % 64 == 0`（完整 wave64 组）；`use_cp_async` 时强制 `num_stages == 2`；禁止 `use_stream_k`；禁止 `use_tma/use_mbarrier/use_warp_spec`；`multi_cast_size_a == multi_cast_size_b == 1` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:173-183` |
| Tuning | `prefill`: block_shape `(32,64,128)`、warp_shape `(32,16,128)`、num_stages 2、num_ctas_per_sm 32、use_cp_async True、其余 False；`small`: block_shape `(16,64,128)`、warp_shape `(16,16,128)`；按 token 数 `[(0,1152,small),(1152,2^31-1,prefill)]` 选择 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:191-200` |
| ELF 符号枚举 | `get_maca_kernel_candidates(path)` 校验 ELF64 LE magic，解析 section header table（`e_shoff` 偏移 40、`e_shentsize/e_shnum` 偏移 58），遍历 `SHT_SYMTAB(2)/SHT_DYNSYM(11)`，要求 `sh_entsize >= 24` 且 `sh_size % entsize == 0`；符号 `info & 15 in (2, 10)`（STT_FUNC 或处理器专用 kernel type 10）且 `st_shndx != 0`、名字非空、去重；返回的是候选名而非导出证明 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:15-53` |

### 头文件/launcher 覆写：TMA、mbarrier、Stream-K 被禁用

- `prepare_headers` 生成 overlay（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:100-185`）：
  - `utils/ptx/barrier.cuh`：`sync_part_threads<S,T,B>()` 断言 `S==T`（部分 CTA barrier 未移植）并 `__syncthreads()`；`mbarrier_init_sync<Cluster>()` 断言 `!Cluster`；`barrier_acquire/release` 系列标注 `__attribute__((error("Stream-K is not yet ported")))`；`mbarrier_wait/arrive` 标注 `error("Async barriers are not yet ported")`。
  - `memory/s2r_loader`、`wmma`、`loader_a` 等通过 `patch_mma_code`/`patch_wmma_native_accum`/`patch_native_a_loader` 替换为 `humming_maca_mma.cuh` / `humming_maca_types.cuh` 适配实现（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:8-98` 需另读；本卡只引 100-185 的覆盖与 180-184 的 mask 修正）。
  - 显式把 `__shfl_xor_sync(0xffffffff, val, 4)` 改为 `__shfl_xor_sync(~0ULL, val, 4, 32)`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:180-184`）；新增 `ld_shared`/`st_shared` 用 `__shfl_sync(~0ULL, ..., 32)` 保留逻辑 32-lane ldmatrix 片段；`warp_reduce_add` 用 `__shfl_xor_sync(~0ULL, value, delta, 32)`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:132-177`）。
  - 移除 `humming/kernel/humming.cuh` 的 `__grid_constant__` 前缀（TMA 禁用后 tensor map 只是普通指针，ABI 不需要 grid-constant 存储）；`humming_maca_types.cuh` 定义 64B 对齐的占位 `HummingMacaTensorMap`（仅用于解析被丢弃的 TMA 模板）。
- `prepare_launcher`/`install_launcher`（`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-52`、`:55-77`）：
  - 把上游 ELF 符号判定改成 `(info & 0xF)==2 || (info & 0xF)==10) && shndx != 0`，并把 `shdr.sh_offset + sym.st_value` 改为 `- shdr.sh_addr`（注释：NVIDIA cubin 用 section-relative 值，MACA ELF 用虚拟地址）。
  - 覆写 `tma.h`：`make_tma_desc` 只要 `tensor.has_value() || !dims.empty()` 就 `ASSERT_CHECK(..., "TMA is disabled on the MACA Humming backend")`；用 `cuFuncSetAttribute(MAX_DYNAMIC_SHARED_SIZE_BYTES)` + 单 CTA `cuLaunchKernel(func, num_ctas,1,1, num_threads,1,1, smem, stream, ...)` 替代原 cluster launch；`multi_cast_size_a/b == 1` 断言 `"Cluster launch is disabled on the MACA Humming backend"`。
  - `install_launcher` 编译 `humming_launcher_maca`：include `$MACA_PATH/tools/cu-bridge/include` 与 `include/cccl`，链接 `-L... -lcuda -lmcruntime -lc10_cuda -ltorch_cuda`，编译 `-O2 -DUSE_TORCH_STABLE_API=0`，并替换 `humming.ops.utils.init_humming_launcher`。

### `humming_maca_copy.cuh`：MACA 直接拷贝语义

- `humming_maca_direct_copy<T>(src, dst)` 仅当 `__activemask() == ~0ULL`（完整物理 wave 全部活跃）时使用 `__builtin_mxc_ldg_b32/64/128_bsm(dst, src, 0, -1, true, true, false, true)`，否则回退 `*dst = *src`；注释说明 SDK 直接拷贝原语会把非活跃 lane 清零，因此仅允许无条件、整物理 wave 调用（`sglang/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh:4-21`）。
- `legacy_load<Async,...>`：`Async=true` 走 direct copy，否则普通解引用；`legacy_load_pred`/`legacy_load_zfill`/`legacy_load_zfill_pred` 保留普通 load 与精确 store 语义（`:23-39`）。
- `cp_async_commit_group()` 为空操作；`cp_async_wait_group<N>()` 调用 `__builtin_mxc_arrive(64)`（注释：MACA 计数已发射的 operation 而非 CUDA commit group，每次 wait 排空全部操作，比 wait_group<N> 更强，仅验证 2 阶段）；`cp_async_commit_mbarrier` 声明为编译错误（`:41-49`）。

## SGLang JIT 构建链：is_maca_runtime、cucc 回退与 maca_compat.h

| 环节 | MACA 行为 | 证据 |
|---|---|---|
| 运行时判定 | `is_maca_runtime()` = `"metax" in torch.__version__`；AOT `platform.is_maca()` 同判定；`use_mcoplib` 读取 `SGLANG_USE_MCOPLIB` 环境变量 | `sglang/python/sglang/kernels/jit/utils/common.py:66-67`；`sglang/python/sglang/kernels/aot/python/sgl_kernel/platform.py:7-17` |
| toolkit 根 | `cuda_home()`：优先 `CUDA_HOME`/`CUDA_PATH`，其次 `shutil.which("nvcc")`，若 MACA 且无 nvcc 则 `$MACA_PATH/tools/cu-bridge`（默认 `/opt/maca/tools/cu-bridge`），否则 `/usr/local/cuda` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:43-52` |
| 设备编译器 | `device_compiler_path()`：默认 `cuda_home()/bin/nvcc`；若 MACA 且该文件不存在 → `cuda_home()/bin/cucc`；`maca_home()` 优先 `MACA_PATH`，否则由 `cu-bridge` 路径向上推导（`parents[1].name=="cu-bridge" && parents[2].name=="tools"`），默认 `/opt/maca` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:74-109` |
| 默认 flags | `get_default_target_flags()`：MACA 命中 else 分支返回 `[arch.jit_flag, "-std=c++20", "-O3", "--expt-relaxed-constexpr"]`，其中 `jit_flag = -DSGL_CUDA_ARCH={major*100+minor*10}`；`ArchInfo` 的 suffix 由 `_cuda_arch_suffix(major,minor)` 决定（major<9 → 空串） | `sglang/python/sglang/kernels/jit/utils/arch.py:26-38`、`sglang/python/sglang/kernels/jit/utils/arch.py:109-132` |
| 目标 flags | `target_flags()`：MACA 返回 `["-gencode=arch=compute_{major}{minor}{suffix},code=sm_{...}"]`（值来自 `get_jit_cuda_arch()`，以 host 检测为准，保证进缓存键） | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:160-171` |
| 强制 include | `base_cuda_flags()`：`["-Xcompiler", "-fPIC"]` + MACA 时追加 `["-include", "sgl_kernel/maca_compat.h"]` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:184-190`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:4-11` |
| 链接 | `base_link_flags(with_device=True)`：MACA 追加 `-L{maca_home}/lib`、`-L{maca_home}/lib64`、`-lruntime_cu` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:200-219` |
| PDL | `is_arch_support_pdl()`：若 `is_maca_runtime()` 直接 False（不再看 major≥9） | `sglang/python/sglang/kernels/jit/utils/arch.py:172-176` |
| `maca_compat.h` | 仅在 `__MACACC__` 下、且 `!(__grid_constant__) && !__has_attribute(grid_constant)` 时 `#define __grid_constant__`（cu-bridge 缺少 grid-constant 限定符） | `sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11` |
| `BuildSpec` | 冻结 struct：`module_args, cpp_files, cuda_files, cpp_wrappers, cuda_wrappers, cflags, cuda_cflags, ldflags, include_paths, header_only`；`module_name = "sgl_kernel_jit_" + "_".join(module_args)`；header_only 时生成 `main.cpp`/`cuda.cu` 包装并用 `TVM_FFI_DLL_EXPORT_TYPED_FUNC` 导出 | `sglang/python/sglang/kernels/jit/utils/compile/spec.py:40-122` |
| `load_jit` | 构造 `BuildSpec`（`cuda_cflags = get_default_target_flags()+extra`）→ `ninja.generate(spec)` → `cache.compute_build_key(spec, build_file)` → `build_key_dir` → `_find_prebuilt`（fast path 无锁）→ `_build_lock(scope)`（`fcntl.flock(LOCK_EX)`）内复查 prebuilt → 随机 `staging = scope/".staging-<uuid>"` 构建并 `_load` → `cache.commit_build(...)` 原子发布 → finally 清理 staging | `sglang/python/sglang/kernels/jit/utils/compile/loader.py:103-190` |

> 说明：`loader.py` 中还有针对另一后端的 `extra_cuda_cflags` 过滤与编译日志分支（`sglang/python/sglang/kernels/jit/utils/compile/loader.py:82-95`），MACA 不命中这些分支；`toolchain.py` 的 `gpu_arch_name()` 对 MACA 返回 `get_jit_cuda_arch().target_name`（`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:122-137`），在 `sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-163` 的注释里 C600U 报告兼容版本 8.7，因此其 JIT suffix 为空、`jit_flag=-DSGL_CUDA_ARCH=870`、`target_flags` 为 `-gencode=arch=compute_87,code=sm_87`（具体由 cucc 解释）。

## HiCache 寄存器传输：32-lane 逻辑拷贝组、128 B group 与 block quota

### 内核组织（`hicache.cuh`）

| 项 | 规则 | 证据 |
|---|---|---|
| 逻辑拷贝组 | `kCopyGroupThreads = 32`，源码注释明确“不是硬件 warp/wavefront 大小”（wave64 上 1 个 wavefront 容纳 2 个独立 32 线程组）；传输 kernel 不使用 shuffle/ballot/barrier/shared memory 等跨 lane 通信 | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:21-25` |
| 每 worker lane | `copy_lanes_per_worker<kUnroll>() = 32/kUnroll`，要求 `0<kUnroll<=32` 且整除 32 | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:27-33` |
| 向量 package | `get_mem_package<kUnit>()`：16→`uint4`、8→`uint2`、4→`uint1` | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:42-56` |
| 便携访存 | `__MACA_ARCH__||__MACACC__||__MACA__||__MXCC__` → `SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1`；MACA 下 `load_nc`/`store_nc` 直接 `return *src` / `*dst = value`，非 MACA 才用 PTX no_allocate 提示或非临时内建 | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:58-62`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:105-181` |
| group 宽度 | `group_fits(bytes, lanes, group)`：`group%lanes==0 && bytes%group==0 && group/lanes∈{4,8,16}`；`pick_group_bytes` 在 MACA 分支只尝试 128 B（否则 0） | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:64-87` |
| kernel launch bounds | 便携访存分支下 `SGL_HICACHE_KERNEL = __global__ __launch_bounds__(kBlockSize)`，非便携分支是 `__launch_bounds__(kBlockSize, 1)` | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:227-231` |
| per-layer 传输 | `static_assert(kBlockSize % 32 == 0)`；`kLanesPerWorker=32/kUnroll`；`kWorkersPerBlock=kBlockSize/kLanesPerWorker`；`kNumWorkers=kWorkersPerBlock*kBlockQuota`；每 worker 依次 `load_vec(k)→load_vec(v)→store_vec(k)→store_vec(v)`（先发两 load 再两 store，避免编译器把 V load 推迟） | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:261-302` |
| all-layer 传输 | 同样 worker 布局，外层 `for layer<num_layers` 从 `k_ptr_src[layer]`/`v_ptr_src[layer]` 取 per-layer 指针数组；`TensorMatcher` 要求指针张量为 uint64 | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:304-354`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:502-558` |
| host grid | `num_blocks = min(div_ceil(length, kWorkersPerBlock), kBlockQuota)`；`kBlockSize` 由 Python 传 1024；`length` 转 uint32；支持 int32/int64 indices 模板分派 | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:485-500`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:542-557` |
| page-unified load-back | `hicache_transfer_per_layer_page_unified`：每线程 16 B，Grid-stride；`src_offset = (((((page*num_groups+group)*num_layers+layer_id)*kComponents+kv)*page_size+token_in_page)*kElementSize)+vec*16`，`dst_offset=(dst_token*num_groups+group)*kElementSize+vec*16`；host 要求 `src/k_cache_dst/v_cache_dst` 16B 对齐且 `num_blocks=min(ceil(total_vecs/kBlockSize), kBlockQuota)` | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:378-415`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:759-766` |

### Python 侧常量与分派（`hicache.py`）

- `DEFAULT_BLOCK_QUOTA` 与 `GROUP_BYTES`：MACA 不命中另一后端标志，因此 `DEFAULT_BLOCK_QUOTA=2`、`GROUP_BYTES=(128,)`、`COPY_GROUP_THREADS=32`（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:20-31`）。`_jit_hicache_module` 固定 `num_threads=1024`，导出 `launch_one/launch_all/launch_one_mla/launch_all_mla`（`:34-54`）。
- `use_hicache_tma_kernel`：`if <另一后端> or not env("SGLANG_HICACHE_TMA_TRANSFER") → False`；`element_size % 16 != 0 or capability[0] < 9 → False`；`page_size % hicache_tma_rows_per_chunk(element_size) != 0 → False`；再尝试加载 `kvcacheio/hicache_tma.cuh` 并检查 `fits_device`（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:122-144`）。C600U 报 8.7 → `capability[0]<9` 直接拒绝；C500 同样 <9。TMA 参数：`TMA_STAGE_BYTES=32*1024`、`TMA_NUM_STAGES=6`、`TMA_STORE_WARPS=4`、`TMA_BLOCK_QUOTA=4`（`:86-94`），仅在 NVIDIA 9.x+ 路径有意义。
- `_default_unroll`：`element_size<=512 → 4`、`<=1024 → 2`、否则 `1`（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:216-224`）；`_tiles_across_lanes` 镜像 `pick_group_bytes`，只对 `GROUP_BYTES=(128,)` 与 32/ unroll 组合校验（`:202-213`）。因此 MACA 下 `element_size=576`（源码注释提到的 MLA 576 B 行）不被 128 整除，`can_use_hicache_jit_kernel` 返回 False；`can_use_write_back_jit_kernel` 则只检查 `element_size % 16 == 0`，会尝试加载 staged 模块（`:147-199`）。
- 资源换算（C500：wave=64，AP=104）：默认 `unroll=4`（element≤512）→ `lanesPerWorker=8`，`kWorkersPerBlock=1024/8=128`，`package=128/8=16 B`；`kBlockSize=1024` = 16 个物理 wave；`kBlockQuota=2` → 最多 2 个 block、共 32 waves，即只有 2 个 AP 各半满（16/32 waves），在 104 AP 上仅占约 2 AP；调大 `block_quota` 才能铺开（源码注释把 quota 描述为“与 forward 争用 SM 的可调参数”）。

## HiCache 写回与 MoE permute prepare：staged relayout、memcpy 回退与 lower_bound

### 重排与写回（`relayout.cuh` / `staged_write_back.cuh`）

- `hicache_relayout_kernel<Index,kElementSize,kIsMLA>`：`static_assert(kElementSize % 16 == 0)`；`kVecBytes=16`、`kVecPerItem=kElementSize/16`；`total_vecs = num_pages * page_size * num_layers * kVecPerItem`；每线程 grid-stride 解码 `page_id/page_vec_id/token_in_page/layer_id/vec_id`，`src_page = indices_src[page_id]`、`src_token = src_page + token_in_page`，从 `k_ptr_src[layer_id]` 的 `src_token*kElementSize + vec_id*16` 读 `uint4` 并写 staging 线性位置 `linear_vec_id*16`；host `kRelayoutBlockSize=256`、`grid=ceil(total_vecs/256)`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:19-88`）。
- `HiCacheStagedWriteBackKernel::run_staged_impl`（staged write-back 主路径）：校验 staging `(T,N,D)` 为 device、cache dst `(-1,N,D)` 为 CPU/GPUHost、指针数组 `(N,) uint64`、`page_indices_src` 为 int32/int64 device、`dst_indices_cpu` 为 int64 CPU/GPUHost；`T == P*page_size`、`kElementSize == D*dtype_bytes`、`kElementSize%16==0`；先 `launch_hicache_relayout_kernel` 生成 staging，再 `try_copy_page_first_pages_batch` 批量拷贝，失败则 `copy_page_first_pages_fallback`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:186-291`）。
- **批量拷贝门控**：`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:11` 以“排除另一后端宏、且 `defined(CUDA_VERSION) && CUDA_VERSION >= 12080`”的条件编译包住 `cudaMemcpyBatchAsync` 函数指针类型与 `get_cuda_memcpy_batch_async`（`dlsym(RTLD_DEFAULT, "cudaMemcpyBatchAsync")`）；`try_copy_page_first_pages_batch` 在 `CUDA_VERSION < 12080`、或驱动 `<12080`、或符号缺失、或首页字节 `<128 KiB`（`kLargeCopyThresholdBytes`）时返回 false；成功时填充 `cudaMemcpyAttributes`（`srcAccessOrder=Stream`、src device `device_id`、dst host 0）并一次提交最多 `src_ptrs.size()*num_pages` 条拷贝；遇到 `cudaErrorNotSupported/CallRequiresNewerDriver/InvalidValue` 清错并回退（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:110-184`）。**MACA 判定**：另一后端宏未定义，但 `CUDA_VERSION` 是否 ≥12080 由 cucc 预处理决定（vLLM-metax 同仓注释称 MACA 报告的兼容版本低于 12.0，仅作参考）；若不满足，MACA 上每条 page 走 `copy_page_first_pages_fallback` 的逐页 `cudaMemcpyAsync(..., cudaMemcpyDeviceToHost, stream)`，没有批量合并（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:64-92`）。
- **page-unified write-back**：`hicache_page_unified_relayout_kernel<Index,kGroupBytes,kIsMLA>` 把源设备层缓存按目标页顺序 `(page,group,layer,kv,token,vec)` 写入 staging：`src_page=src_pages[page]`、`src_token=src_page*page_size+token`、`ptrs=(kv==0?k_ptr_src:v_ptr_src)`、`src=ptrs[layer]+(src_token*num_groups+group)*kGroupBytes+vec*16`；host 校验 `B*dtype == num_groups*L*kComponents*page_size*kGroupBytes`、staging 16B 对齐、`dst_pages` 每个值在 `[0,dst.size(0))`；`blocks=min(ceil(total_vecs/256),65535)`，然后 `try_copy_page_first_pages_batch({staging},{dst},dst_ids,P,1,...)`，回退用 `page_size=1` 的 fallback 逐页 `cudaMemcpyAsync`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:328-394`；kernel 见 `sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:90-131`）。

### MoE permute prepare（`moe_permute_prepare.cu` / `.py`）

- Python 入口 `moe_permute_prepare(topk_ids, num_experts, use_int64_offset=False, is_ep=False)`：校验 int32/CUDA；`sorted_topk_ids, reorder_ids = torch.sort(topk_ids.flatten())`（在设备上用 PyTorch sort）；分配 `expert_offsets`（int64 if use_int64_offset else int32，长度 num_experts+1）与 `src2dst`（int32，长度 numel）；调用 custom op `_moe_permute_prepare_out`（`sglang/python/sglang/kernels/ops/moe/moe_permute_prepare.py:23-77`）。
- kernel `moe_permute_prepare_kernel`：`tid = blockIdx.x*blockDim.x + threadIdx.x`，`stride = gridDim.x*blockDim.x`；`neg_count = is_ep ? lower_bound(sorted_topk_ids, numel, 0) : 0`；`for (e=tid; e<=num_experts; e+=stride)`：`offset = (e<num_experts) ? lower_bound(sorted_topk_ids, numel, e) - neg_count : numel - neg_count`，按 `use_int64_offset` 写 int64/int32 到 `expert_offsets[e]`；`for (i=tid; i<numel; i+=stride) src2dst[reorder_ids[i]] = i - neg_count`（`sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:23-70`）。
- host 校验：`sorted_topk_ids` int32 1D、`reorder_ids` int64 1D 同长度、`src2dst` int32 同长度、`expert_offsets` 长度 `num_experts+1` 且类型与 `use_int64_offset` 匹配；`num_experts < INT32_MAX`、`numel <= INT32_MAX`；`threads=256`、`blocks=max(1, ceil(max(numel, num_experts+1)/256))`；`cudaGetLastError` 检查后经 `TVM_FFI_ICHECK` 报错（`sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:72-123`）。该 kernel 无 MACA 专用分支，直接复用普通 CUDA kernel 启动与 `torch.sort`；总工作量 = `numel` 次 `lower_bound`（每线程 `ceil(numel/stride)` 次、每次 O(log numel)）+ 线性 `src2dst` 写。
- `math.cuh` 的通用设备数学：`sigmoid_fast = 1/(1+__expf(-x))`、`silu_fast = x*sigmoid_fast`、`softplus_fast = x>20 ? x : log1pf(__expf(x))`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:65-81`）；`fma_f32_bf16` 与 `add_f32x2` 仅在 `SGL_ARCH_BLACKWELL_OR_GREATER` 下发 PTX `fma.rn.f32.bf16`/`add.rn.f32x2`，否则回退 `fmaf(cast<fp32_t>...)` 与逐分量 `__fadd_rn`（`:95-130`）——MACA 不应假定该宏为真，默认走标量回退；`fast_mod_div_u32_t` 用 `log2_ceil=32-countl_zero(d-1)`、`p=31+log2_ceil`、`magic=((1<<p)+d-1)/d`、`shift=p-32`，除 1 特判，除/模用 `__umulhi(n,magic)>>shift` 与 `n-(n/d)*d`，注释警告 `divisor < 2^31` 且 dividends 过大会出错（`:132-177`）。

## 资源方程、陷阱与 Trick 五问

### 资源方程（C500：104 AP，wave=64，SMEM=64 KiB/AP，L2=8 MiB；C600U 报 capability 8.7）

```text
DCP Peer Merge (仅 C600, world=4):
  每 workspace = 1024 B header + 2 * round_up(t*2 + n*4, 256)
    t = b*64*512, n = b*64  →  b=64 时 t=2,097,152（out 4 MiB）, n=4096（16 KiB）
  每 rank 最大 ~8.4 MiB；8 workspace/组，组总额 ≤64 MiB
  _pack grid = ceil(t/1024)；_merge grid = (b, 16)，每 program D=512
  peer_ready <<<1, 64>>>，仅 tid 0 工作，自旋上限 10,000,000
Humming MACA (C600-U/UL):
  num_threads % 64 == 0；use_cp_async → num_stages == 2；禁 use_stream_k/tma/mbarrier/warp_spec；multi_cast=1
  tuning block_shape: small (16,64,128), prefill (32,64,128)；warp_shape small (16,16,128), prefill (32,16,128)
  num_ctas_per_sm=32；阈值 1152 tokens
SGLang JIT:
  is_maca_runtime = "metax" in torch.__version__；PDL = False
  device compiler = $MACA_PATH/tools/cu-bridge/bin/cucc；-include sgl_kernel/maca_compat.h
  target = -gencode=arch=compute_<maj><min><suf>,code=sm_<maj><min><suf>（C600U 8.7→870）
  HiCache: COPY_GROUP_THREADS=32；GROUP_BYTES=(128,)；DEFAULT_BLOCK_QUOTA=2；block=1024
  unroll 4 → lanesPerWorker=8 → workersPerBlock=128 → package 16 B；quota 2 → 2 blocks × 16 waves = 32 waves
  staged relayout: block=256, grid=ceil(total_vecs/256), total_vecs=P*page_size*N*(kElementSize/16)
  page-unified write-back: block=256, blocks=min(ceil(total_vecs/256), 65535)
  MoE prepare: threads=256, blocks=max(1, ceil(max(numel, num_experts+1)/256))
```

### 陷阱清单（按风险排序）

1. **C600 peer merge 的实验性/硬编码门槛（P0）**：文件头写明实验、默认禁用；硬要求 `world_size==4`、`'C600' in device_name`、`(b,64,512)` bf16、lse f32 `(b,64)`、sink 16 元素、out/lse 连续（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-139`）；C500/C550 或形状不符一律返回 None，走标准 merge。`PeerMerge` 还二次 assert `h==64 && d==512 && world_size==4`（`:56-63`）。任何把 `_MAX_ROWS` 调大或改变头维的改动都要同步 `_pack`/`_merge` 的 `H//4` 与 `16` 硬编码。
2. **peer_ready 超时只置 error 不中止（P1）**：`peer_ready` 自旋 10,000,000 次仍不满足时写 `error[0]=epoch`，kernel 正常退出；异常只在 Python `try_peer_merge` 的非 capture 分支通过 `workspace.error.item()` 检查（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:168`；`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:11-19`）。graph capture 期间调用不会 host 检查；超时后 error 不自动清零，后续调用持续抛错，直到新建 workspace。
3. **MACA shuffle 掩码必须 64-bit 全 wave + 显式 width=32（P1）**：SGLang Humming headers 把 `__shfl_xor_sync(0xffffffff, val, 4)` 改成 `__shfl_xor_sync(~0ULL, val, 4, 32)`，`ld_shared`/`st_shared`/`warp_reduce_add` 用 `__shfl_sync(~0ULL,...,32)` / `__shfl_xor_sync(~0ULL,...,32)`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:132-184`）。这直接证明 wave64 下逻辑 32-lane 子组需要 64 位 mask；vLLM 卡中 `VLLM_SHFL_*` 的 `uint32_t(-1)` 在同类子组上存在 mask 覆盖风险，需实测或按此方式修正。
4. **Humming 仅 C600U、W4A8/FP8、且无 TMA/mbarrier/Stream-K（P1）**：`check_c600u_dtype` 把 `a_dtype` 限定 `float8e4m3`、`b_dtype=float4e2m1`、`c_dtype=bfloat16`、`use_fused_e8m0_scale`，且设备名只能 `MetaX C600-U/UL`（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-170`）；`check_maca_config` 禁 `use_stream_k/tma/mbarrier/warp_spec` 且 `use_cp_async` 必须 `num_stages==2`（`:173-181`）；headers 对 Stream-K/mbarrier 是编译期 `error`（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:108-127`），launcher 的 `make_tma_desc` 断言 TMA 禁用（`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:18-27`）。超出这组配置的 Humming 方案不能在 MACA 上直接启用。
5. **`humming_maca_direct_copy` 依赖 `__activemask()==~0ULL`（P1）**：SDK 直接拷贝原语会把非活跃 lane 清零，因此仅当完整物理 wave 全部活跃时才使用 `__builtin_mxc_ldg_b32/64/128_bsm(..., true, true, false, true)`；谓词版本（`legacy_load_pred/zfill*`）刻意保留普通 load（`sglang/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh:4-39`）。任何在分支内/部分活跃场景调用 direct copy 都会得到错误的 0 填充或性能退化；`cp_async_wait_group<N>` 会 `arrive(64)` 排空全部已发射操作，比 CUDA wait_group<N> 更强，不能当作“按 N 分组”的细粒度等待（`:41-49`）。
6. **HiCache 在 MACA 上只有 128 B group、576 B MLA 行走不了 JIT（P1）**：`pick_group_bytes` 在非另一后端的 MACA 分支仅 `group_fits(...,128)`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:75-87`）；`GROUP_BYTES=(128,)`（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:28-31`）；`_tiles_across_lanes` 对 576（576%128≠0）返回 False → `can_use_hicache_jit_kernel` 返回 False，回退非 JIT 路径（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:147-213`）。`can_use_write_back_jit_kernel` 只查 `element_size%16==0`，staged 路径可用 576 但走的是 `relayout` 的 16B 向量 + memcpy，而非 `load_vec` 128B group。
7. **HiCache quota=2 的并发上限（P1/P2）**：MACA `DEFAULT_BLOCK_QUOTA=2`、block=1024（16 waves/block）→ 最多 2 blocks = 32 waves，只覆盖 2 个 AP 各半满（C500 有 104 AP）。默认情况下 HiCache 传输并不铺满设备；需要更高带宽时可调 `block_quota`，但源码注释提醒它与 forward 争用 SM（`sglang/python/sglang/kernels/ops/kvcache/hicache.py:22-23`、`:86-94`）。`TMA_BLOCK_QUOTA=4` 仅对 NVIDIA TMA 路径有意义，MACA 不命中。
8. **staged write-back 的 `cudaMemcpyBatchAsync` 门控可能使 MACA 逐页回退（P1/P2）**：`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:11` 与 `:102` 需 `CUDA_VERSION >= 12080`，且运行时还需驱动 ≥12080、`dlsym` 到符号、首 page ≥128 KiB（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:94-184`）。不满足时 `copy_page_first_pages_fallback` 对每页调用一次 `cudaMemcpyAsync(..., cudaMemcpyDeviceToHost)`（`:64-92`），page 数大时提交开销线性增长；需要确认 cucc 的 `CUDA_VERSION` 值。
9. **`hicache_page_unified_relayout_kernel` 的 grid 截断与对齐要求（P2）**：`blocks = min(ceil(total_vecs/256), 65535)`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:380-387`）；kernel 内用 grid-stride 处理超出部分。host 强制 `staging` 16B 对齐（`:360`）与 `B*dtype` 精确相等（`:357-359`），shape 不满足直接 RuntimeCheck 失败。
10. **JIT 编译器缓存键包含 adapter 源码哈希但主机路径不在键内（P2）**：`load_jit` 缓存键来自 `BuildSpec`（含 flags/include paths）+ ninja 文本（`sglang/python/sglang/kernels/jit/utils/compile/loader.py:117-122`；`sglang/python/sglang/kernels/jit/utils/compile/spec.py:40-52`），所以 `MACA_PATH` 的包含目录若改变但 flags 字符串相同，理论上可能命中旧产物；Humming 桥额外把 adapter 目录 `*.py/*.cuh` 内容哈希与 `cucc --version` 写入签名（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:139-149`）。排障时优先清 `~/.cache` 下对应 build_key 目录或设 `SGLANG_JIT_FORCE_RECOMPILE`（loader `_find_prebuilt` 读取，见 `sglang/python/sglang/kernels/jit/utils/compile/loader.py:193-200`）。
11. **`math.cuh` 的 Blackwell+ PTX 与 `fast_mod_div_u32_t` 范围（P2）**：`fma_f32_bf16`/`add_f32x2` 的 PTX 仅在 `SGL_ARCH_BLACKWELL_OR_GREATER` 启用（`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:99-130`）；MACA 若误定义该宏会导致汇编错误/未定义；`fast_mod_div_u32_t` 注释只保证 `divisor < 2^31` 且被除数过大出错（`:132-162`），非负 uint32 除模时不要用于 ≥2^31 的 n。
12. **`dcp_peer_merge_maca.py` 的 `Path.home()` 缓存与 `mxcc` 硬路径（P2）**：`_native_library_path` 依赖 `/opt/maca/mxgpu_llvm/bin/mxcc` 与 `-I/opt/maca/include -L/opt/maca/lib` 的硬编码（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:110-123`）；MACA 安装路径不同即编译失败；编译只在 `PeerMerge.__init__` 时发生（首次非 capture 调用前），若环境缺少 mxcc 则 `try_peer_merge` 会抛 RuntimeError 而不是返回 None（`_native_library_path` 在 `PeerMerge.__init__` 调用于 `:58`），调用方需自行捕获或预先检查。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| DCP peer merge：epoch 奇偶双槽 + `_pack`/`_merge`（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:31-55`、`:56-104`） | 每 rank 先写本地/peer workspace 再做 4 路 softmax 合并，避免跨卡 all-gather 大张量；每 rank 只负责 16 个 head 的合并输出（b,16,512），通信量 = 4×(b*64*512 bf16 + b*64 f32) | 需 IPC 映射与 8.4 MiB/rank 工作区上限、`__threadfence_system` 与 10M 自旋、graph capture 禁止新建 workspace；固定 world=4/C600/形状 | sink 作为额外观测（value=0 的 logit）；NaN/+inf sink 令结果为 0，NaN/inf lse 权重置 0、NaN/inf value 置 0；`denom>0` 保护；四路归约顺序固定（i=0..3），浮点结果确定但与非融合/不同归约顺序有 ulp 差异 | C500/C550、非 C600、形状不匹配、capture 首次分配、任一 rank OOM → 回退标准 merge；每 rank 只合并 16 head 但 `_pack` 拷贝全部 64 head，若只产出局部 head 会有浪费 | 跨卡 / 主机+device |
| `peer_ready<<<1,64>>>` 的 volatile 就绪数组与 128 B 间隔（`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:3-24`） | 用 1 个线程轮询 4 个 int 标志（`[16+rank*32]`），避免原子队列；每个 rank 的 readiness 槽间隔 128 B 降低同一 cache line 争用 | 自旋 10,000,000 次上限；依赖 `__threadfence_system` 的强序；用 64 线程启动只为满足整 wave/launch 要求，实际仅 tid 0 工作 | 仅同步/通信，无浮点运算；epoch 单调递增，奇偶槽交替避免覆盖上一轮未读完数据 | 高延迟互联或一侧掉队时自旋占 SM；超时仅置 error，不会自动恢复；launch 64 线程但 63 线程空转 | block / 跨卡 |
| Humming headers 的 32-lane 逻辑 warp 修正：`~0ULL` mask + width 32（`sglang/python/sglang/srt/layers/quantization/humming/headers.py:132-184`） | 在 wave64 上保留 32-lane 子组语义且覆盖完整物理 wave（64 lane 全参与），避免 mask 非法或跨组污染 | 需要显式 width 参数；`ld_shared`/`st_shared` 用 `__shfl_sync` 传 64-bit 地址导致额外 shuffle 指令；每个逻辑子组仍需两条 half-wave 路径 | 归约树、ldmatrix 片段布局与 CUDA 32-lane 完全一致；浮点求和顺序与 width=32 分组相同 | 若直接用 0xffffffff 在 wave64 上可能 UB/错值；对非 32 倍数的线程数（Humming 强制 %64）不适用 | warp / device |
| HiCache 128 B group + per-worker 16 B package（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:27-33`、`:64-87`、`:185-221`） | `unroll=4` 时 8 lane × 16 B = 128 B 连续事务，每个 worker 4 轮（512 B 行）；无 shuffle/barrier/smem，仅向量 load/store | `element_size` 必须被 128 整除才满足 `group_fits`；MACA 上无法用 64/32/16 B 窄 group 处理 576 B 行；portable 宏下失去 L1 no-allocate 提示，写回可能污染 L1/L2 | 逐字节/逐 16B 拷贝，无浮点/归约；顺序由 `indices_src/dst` 决定，确定性 | 576/非 128 整除行回退；quota=2 下带宽受 2 AP 限制；block=1024 与 forward 争用 SM；portable load/store 无缓存提示 | worker / block |
| staged write-back：relayout 到设备 staging 用 `cudaMemcpyAsync` 批量/逐页写回（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:64-184`、`:186-291`） | 把离散 page 的 host 写回合并为 staging 顺序排布后的大块 DMA；批量路径一次提交多页；relayout 每线程 16 B 且 grid 与 page_size/layers 解耦 | 需额外 staging（`(T,N,D)` device buffer）；`CUDA_VERSION≥12080`/驱动/符号/128 KiB 门限不满足时逐页 `cudaMemcpyAsync`；`dst_indices` 要求每页首 token 偏移代表整页 | 纯数据搬移，精度不变；DMA 顺序由 `dst_indices_ptr[page_offset*page_size]` 决定，要求目标页连续且每页大小一致 | MACA 若 `CUDA_VERSION<12080` 则无批量收益；page 很小（<128 KiB）也不批量；page_size=1 的 page-unified 回退逐页 | host / device |
| MoE prepare：`lower_bound` 计算 expert offsets + `src2dst` 反向映射（`sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:23-70`） | 用二分定位 sorted topk 边界（O(log numel)）替代扫全表；同时产出 `expert_offsets` 与 `src2dst`，省一次 kernel 与 extra pass | 每个 expert 边界一次 lower_bound（num_experts+1 个线程任务），numel 大且 num_experts 大时二分 cost 明显；`is_ep` 额外一次 `lower_bound(...,0)` 与 `neg_count` 减法 | 依赖 `torch.sort` 的稳定/确定顺序；expert offset = 第一个 ≥e 的位置 - neg_count；`src2dst[reorder_ids[i]] = i - neg_count` 与排序后位置一致；纯整数确定 | numel 相对 num_experts 小时 threads 仅 256×blocks；`reorder_ids` 长度必须等于 numel；`numel` > INT32_MAX 被 host 拒绝；`neg_count` 语义仅在 `is_ep` 正确 | block / 主机 |
| `fast_mod_div_u32_t`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:132-177`） | 用一次 `__umulhi` + 移位替换 uint32 常量除法（用于 MoE/量化索引分解）；除 1 走恒等快路 | 构造函数需要 `std::countl_zero`（C++20 constexpr）；要求 `divisor<2^31` 与 `n` 不越界；`operator%` 仍调用一次除法再做乘减 | magic 计算 `magic=ceil(2^p/d)`、`p=31+ceil(log2 d)`、`shift=p-32`；对合法范围与整数除法等价，无浮点误差；对非法范围结果错误 | 大 n（≥2^31）或 divisor≥2^31 错误；运行时非常量 divisor 无法用模板；`operator%` 非真正省除法（`n-(n/d)*d` 仍有一次除法） | 线程 / 标量 |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 快照 |
|---|---|---|
| `sglang` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `maca-deepdive-sglang-1c1ca8ba` |

### 关键行段索引

- **C600 peer merge**：`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-55`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:56-104`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-169`；`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:1-24`。
- **Humming 桥**：`sglang/python/sglang/srt/layers/quantization/humming/maca.py:15-53`；`sglang/python/sglang/srt/layers/quantization/humming/maca.py:56-188`；`sglang/python/sglang/srt/layers/quantization/humming/maca.py:191-200`；`sglang/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh:1-49`；`sglang/python/sglang/srt/layers/quantization/humming/headers.py:100-185`；`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-77`。
- **JIT 构建链**：`sglang/python/sglang/kernels/jit/utils/common.py:66-67`；`sglang/python/sglang/kernels/jit/utils/arch.py:109-132`；`sglang/python/sglang/kernels/jit/utils/arch.py:172-176`；`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:43-52`；`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:97-109`；`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:160-219`；`sglang/python/sglang/kernels/jit/utils/compile/loader.py:104-190`；`sglang/python/sglang/kernels/jit/utils/compile/spec.py:40-94`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11`；`sglang/python/sglang/kernels/aot/python/sgl_kernel/platform.py:1-17`。
- **HiCache**：`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:21-33`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:58-93`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:105-181`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:261-302`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:378-415`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:485-500`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:759-766`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:19-88`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:90-131`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:11-62`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:64-184`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:186-291`；`sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:328-394`；`sglang/python/sglang/kernels/ops/kvcache/hicache.py:20-31`；`sglang/python/sglang/kernels/ops/kvcache/hicache.py:86-144`；`sglang/python/sglang/kernels/ops/kvcache/hicache.py:147-224`。
- **MoE / math**：`sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:23-123`；`sglang/python/sglang/kernels/ops/moe/moe_permute_prepare.py:14-77`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:65-177`。

## 未决问题与验证边界

- **未编译、未上机**：以上启动配置、TMA 禁用、掩码改写、quota 与 memcpy 回退均为固定 HEAD 源码阅读结论；未在 C500/C600-U 真实设备运行 dcp peer merge、Humming W4A8/FP8、HiCache 或 MoE prepare。
- **cucc 的 `CUDA_VERSION`**：`staged_write_back.cuh` 的批量路径与 `try_copy_page_first_pages_batch` 是否在 MACA 上编译取决于 cucc 预定义 `CUDA_VERSION`；需查看 `cucc -dM -E -x maca` 输出。若 <12080，则 staged 写回固定逐页 `cudaMemcpyAsync`。
- **C600U capability 与 JIT flags**：`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-163` 注释称 C600U 报 CUDA 兼容 8.7，但未在仓库中找到实测 capability 输出；对 cap 8.7 而言 `_cuda_arch_suffix(8,7)` 为空、suffix 空；如果实际 cap 不同，`target_flags` 会改变。另需确认 cucc 对 `-gencode=arch=compute_87,code=sm_87` 与 `-DSGL_CUDA_ARCH=870` 的处理。
- **DCP peer merge 的 `_pack`/`_merge` 形状与数据流**：`PeerMerge.assert h==64 && d==512`，`_pack` 拷贝整个 `out`（b*64*512 bf16）与 `lse`（b*64 f32），而 `_merge` 每个 rank 只输出 `(b,16,512)`；本卡按源码注释与公式描述，实际调用方的 out/lse 是“每 rank 4 份部分 attention 结果”还是别的布局需看 DCP attention 调用点确认。
- **`xcore1610` 与 `num_threads % 64`**：peer sync 编译 flag `--offload-arch=xcore1610` 对应 C600-U 架构名，本卡未验证其与 C500 xcore1500/C550 的对应关系；Humming 的 64 线程倍数断言只保证 wave 完整，不保证寄存器/占用最优。
- **HiCache `DEFAULT_BLOCK_QUOTA=2` 是否有意为之**：代码注释只解释 `_is_hip` 一侧调整为 32；MACA 落入 else 的 2 是继承 CUDA 旧值还是刻意设计，需看提交历史/性能测试；若要在 C500 上以 HiCache 打满带宽，需调大 `block_quota` 或改常量并实测。
- **关联卡片**：[vllm-metax-csrc-quantization-and-kv-cache-kernels](../../vllm/guides/vllm-metax-csrc-quantization-and-kv-cache-kernels.md)、[mcpytorch-maca-native-elementwise-reduction-and-sorting](../../../kernel/shared/optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting.md)、[mccl-nccl-protocols-topologies-and-maca-collectives](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md)、[maca-async-copy-barrier-and-schedbound-mechanics](../../../kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics.md)、[c500](../../../metax/hardware/guides/c500.md)。
