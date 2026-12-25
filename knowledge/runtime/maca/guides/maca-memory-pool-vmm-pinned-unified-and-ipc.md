---
type: Guide
title: 'MACA 内存池与 IPC：pinned/unified 主机内存、SOMA 流有序分配、VMM 预留映射、cumem 睡眠与 P2P 句柄'
description: '固定源码审计 MACA 内存路径：maca-samples pinnedMemory/unifiedMemory/soma/asyncExec/simpleIPC/singleProcessMultiGpus/simpleMultiGpusProcess 的 API 序列与生命周期；mcPytorch CachingHostAllocator/CUDAMallocAsyncAllocator/ExpandableSegment/MemPool 的 pinned、SOMA、migrate 与 VMM 实现及 MACA 开关；vLLM-metax cumem_allocator.cpp/cumem.py/sleep_mode_backend 的 mcMemCreate/Export/Import/Map/Unmap/Release 与睡眠唤醒；SGLang peer_kv.py 单节点 VMM alias 与 dcp_peer_merge_maca.py IPC；mcoplib 的 mcIpcOpenMemHandle flag 差异与 close 跨进程死锁记录；列出边界、失败路径与未上机项；status draft。'
tags:
- task.implementation
- task.lookup
- task.validation
- topic.memory
- topic.runtime
- topic.data_movement
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
sources:
- key: sample-pinned
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/pinnedMemory/pinnedMemory.cpp#L31-L119
  locator: 0_Introduction/pinnedMemory/pinnedMemory.cpp
  role: example
- key: sample-unified
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/unifiedMemory/unifiedMemory.cpp#L51-L146
  locator: 0_Introduction/unifiedMemory/unifiedMemory.cpp
  role: example
- key: sample-soma
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L74-L150
  locator: 0_Introduction/soma/soma.cpp
  role: example
- key: sample-async-exec
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncExec/asyncExec.cpp#L44-L76
  locator: 0_Introduction/asyncExec/asyncExec.cpp
  role: example
- key: sample-ipc-child
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L92-L199
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp
  role: example
- key: sample-ipc-parent
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L201-L347
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp
  role: example
- key: sample-single-multi
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp#L152-L326
  locator: 0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp
  role: example
- key: sample-mpi-multi
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp#L58-L163
  locator: 0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp
  role: example
- key: mcpt-host-alloc
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CachingHostAllocator.cpp#L73-L162
  locator: aten/src/ATen/cuda/CachingHostAllocator.cpp
  role: implementation
- key: mcpt-host-register
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CachingHostAllocator.cpp#L222-L282
  locator: aten/src/ATen/cuda/CachingHostAllocator.cpp
  role: implementation
- key: mcpt-async-alloc-rules
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAMallocAsyncAllocator.cpp#L16-L140
  locator: c10/cuda/CUDAMallocAsyncAllocator.cpp
  role: implementation
- key: mcpt-async-alloc-ipc
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAMallocAsyncAllocator.cpp#L630-L660
  locator: c10/cuda/CUDAMallocAsyncAllocator.cpp
  role: constraint
- key: mcpt-expandable
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L300-L420
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-expandable-map
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L422-L564
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-expandable-import
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L566-L720
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-ipc-handle
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L2045-L2068
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-mempool
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/MemPool.cpp#L1-L70
  locator: aten/src/ATen/cuda/MemPool.cpp
  role: implementation
- key: mcpt-driver-api
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/driver_api.cpp#L13-L34
  locator: c10/cuda/driver_api.cpp
  role: implementation
- key: mcpt-alloc-config
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAAllocatorConfig.cpp#L8-L24
  locator: c10/cuda/CUDAAllocatorConfig.cpp
  role: implementation
- key: vllm-metax-cumem-py
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L36-L90
  locator: vllm_metax/device_allocator/cumem.py
  role: implementation
- key: vllm-metax-cumem-sleep
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L237-L369
  locator: vllm_metax/device_allocator/cumem.py
  role: implementation
- key: vllm-metax-cumem-pool
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/cumem.py#L370-L456
  locator: vllm_metax/device_allocator/cumem.py
  role: implementation
- key: vllm-metax-cumem-cpp
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/cumem_allocator.cpp#L119-L263
  locator: csrc/cumem_allocator.cpp
  role: implementation
- key: vllm-metax-cumem-alloc
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/cumem_allocator.cpp#L323-L451
  locator: csrc/cumem_allocator.cpp
  role: implementation
- key: vllm-metax-cumem-free
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/cumem_allocator.cpp#L454-L571
  locator: csrc/cumem_allocator.cpp
  role: implementation
- key: vllm-metax-sleep
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/sleep_mode_backend.py#L29-L77
  locator: vllm_metax/device_allocator/sleep_mode_backend.py
  role: implementation
- key: vllm-metax-cuda-wrapper
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/cuda_wrapper.py#L108-L125
  locator: vllm_metax/distributed/device_communicators/cuda_wrapper.py
  role: implementation
- key: vllm-metax-ipc-flags
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/cuda_wrapper.py#L224-L245
  locator: vllm_metax/distributed/device_communicators/cuda_wrapper.py
  role: implementation
- key: sglang-peer-kv
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/dcp/peer_kv.py#L105-L170
  locator: python/sglang/srt/layers/dcp/peer_kv.py
  role: implementation
- key: sglang-peer-kv-helpers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/dcp/peer_kv.py#L24-L78
  locator: python/sglang/srt/layers/dcp/peer_kv.py
  role: implementation
- key: sglang-ipc-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L56-L105
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: mcpt-symm-mem
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu#L380-L450
  locator: torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu
  role: implementation
- key: mop-ipc-flag
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_minimax_allreduce_rms_multigpu.py#L13-L39
  locator: unit_test/test_minimax_allreduce_rms_multigpu.py
  role: evidence
- key: mop-ipc-analysis
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/docs/minimax_allreduce_rms_qk_analysis.md#L1293-L1314
  locator: docs/minimax_allreduce_rms_qk_analysis.md
  role: reference
aliases:
- maca memory pool vmm pinned unified
- mcMallocHost pinned memory
- soma stream ordered allocator
- maca ipc memory handle and peer access
- maca vmm reserve map unmap
claims:
- id: host-pinned-and-unified
  kind: code
  section: 主机 pinned、managed 与可映射分配
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-pinned
  - sample-unified
  - mcpt-host-alloc
  - mcpt-host-register
  - vllm-metax-cuda-wrapper
  locator: pinnedMemory.cpp#L31-L119; unifiedMemory.cpp#L51-L146; CachingHostAllocator.cpp#L73-L162; cuda_wrapper.py#L108-L125
  note: pinnedMemory 用 mcMallocHost 分配 host 内存、mcMalloc 分配 device 内存、mcMemcpyAsync(..., 0) 在默认流复制后 mcDeviceSynchronize 检查，并 mcFreeHost；README 明示不比较 malloc 性能。unifiedMemory 用 mcMallocManaged 分配三块 managed 内存、host 直接初始化、kernel 读写后 mcDeviceSynchronize 校验，并用 mcFree（不是 mcFreeHost）释放，每步检查 mcGetErrorString。mcPytorch CachingHostAllocator 在 pinned_use_cuda_host_register 为真时走 malloc+prefault+cudaHostRegister，否则 cudaHostAlloc；释放按记录分别 cudaHostUnregister+free 或 cudaFreeHost（MACA 路径经 cu-bridge 映射）。vLLM-metax cuda_wrapper 把 cudaHostRegister/cudaHostUnregister 映射到 mcHostRegister/mcHostUnregister，只返回 raw error code 供调用方回退 pageable。
- id: stream-ordered-soma
  kind: code
  section: 流有序内存池 SOMA 与 async 生命周期
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-soma
  - sample-async-exec
  - mcpt-async-alloc-rules
  - mcpt-async-alloc-ipc
  - mcpt-mempool
  locator: soma.cpp#L74-L150; asyncExec.cpp#L44-L76; CUDAMallocAsyncAllocator.cpp#L16-L140
  note: soma 先 mcDeviceGetAttribute(mcDeviceAttributeMemoryPoolsSupported) 判定支持，再填 mcMemPoolProps（allocType=mcMemAllocationTypePinned, handleTypes=mcMemHandleTypeNone, location.id=device, location.type=mcMemLocationTypeDevice），mcMemPoolCreate 后用 mcMallocFromPoolAsync 分配 A/B/C，同流 mcMemcpyAsync + kernel + D2H + mcFreeAsync，最后 mcStreamSynchronize 校验并 mcStreamDestroy/mcMemPoolDestroy。asyncExec 在不显式建池时对默认流反复 mcMallocAsync/mcFreeAsync（NULL stream）并在循环后 mcStreamSynchronize(NULL)。mcPytorch CUDAMallocAsyncAllocator 说明其 MallocAsync 接口设计为 graph-capture safe，并由 notifyCaptureBegin/AboutToEnd/Ended/Destroy 协调；注释还规定非捕获 cudaMallocAsync 指针不能在 capture 内 cudaFreeAsync，需延迟到 notifyCaptureEnded。该分配器明确不支持 shareIpcHandle/getIpcDevPtr 等接口，会抛 TORCH_CHECK（630-660）。
- id: vmm-reserve-map-unmap
  kind: code
  section: VMM 预留、物理创建、映射与解映射
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpt-expandable
  - mcpt-expandable-map
  - mcpt-expandable-import
  - mcpt-alloc-config
  - vllm-metax-cumem-cpp
  - vllm-metax-cumem-alloc
  note: VMM 调用顺序是 cuMemGetAllocationGranularity -> cuMemAddressReserve(VA) -> cuMemCreate(physical handle) -> cuMemMap(VA, handle) -> cuMemSetAccess -> 使用；释放顺序 cuMemUnmap -> cuMemRelease -> cuMemAddressFree。mcPytorch ExpandableSegment 以 cuMemAddressReserve 预留约 1.125×totalGlobalMem 的 VA，按 2MiB/20MiB 页 cuMemCreate/cuMemMap 扩展；支持 POSIX fd/FABRIC handle 导出导入（cuMemExportToShareableHandle/cuMemImportFromShareableHandle），并在不共享时通过 pidfd_getfd 取 fd；MACA 注释提示 cuMemMap 分配不支持 cudaDeviceEnablePeerAccess，需要逐设备 cuMemSetAccess。CUDAAllocatorConfig 的 MACA 段在 expandable_segments 开启时先查 granularity，非 2MiB 则警告并关闭 expandable_segments。vLLM-metax cumem_allocator.cpp 在默认分支用单 handle，在 MACA 兼容路径按同一顺序 my_malloc：对齐 granularity -> reserve VA -> 回调 Python 记录 handle -> cuMemCreate -> cuMemMap -> cuMemSetAccess；my_free 反向 unmap/release/addressFree。
- id: cumem-sleep-and-share
  kind: code
  section: vLLM-metax cumem 睡眠模式与跨进程共享
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-metax-cumem-py
  - vllm-metax-cumem-sleep
  - vllm-metax-cumem-pool
  - vllm-metax-sleep
  - vllm-metax-cumem-free
  - sglang-peer-kv
  - sglang-peer-kv-helpers
  locator: cumem.py#L36-L90; cumem.py#L237-L369; cumem.py#L370-L456; sleep_mode_backend.py#L29-L77; peer_kv.py#L105-L170
  note: vLLM-metax cumem.py 是 CUDAPluggableAllocator 的 MACA 实现：python_create_and_map/python_unmap_and_release 调 vllm_metax.cumem_allocator；sleep(offload_tags) 对指定 tag 先 cudaMemcpy 备份到 pinned CPU tensor 再 unmap_and_release，其余直接丢弃；wake_up 重新 create_and_map 并回拷；discard 不备份直接 unmap；_python_free_callback 在释放前 torch.accelerator.synchronize 防止 in-flight kernel 与 unmap 竞争。cudagraph_pool() 建独立 cudagraph tag 池并 yield pool id 供 capture_begin 路由；use_memory_pool 在 expandable_segments 开启时临时关闭它并在退出恢复完整配置串。MacaMemBackend.suspend 按 level 保留 weights/runtime/cudagraph；DCP peer_kv.py 用 mcMemCreate + mcMemExportToShareableHandle(POSIX fd) 交换 fd 后 mcMemAddressReserve(world*stride) + 逐 owner mcMemImportFromShareableHandle + mcMemMap + mcMemSetAccess，把所有 rank 映射到同一连续 VA 范围，卸载时先 torch.cuda.synchronize 再 unmap。
- id: ipc-handles-and-p2p
  kind: code
  section: IPC 句柄、事件与 P2P 启用
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-ipc-child
  - sample-ipc-parent
  - mcpt-symm-mem
  - mcpt-ipc-handle
  - vllm-metax-cuda-wrapper
  - vllm-metax-ipc-flags
  - mop-ipc-flag
  - mop-ipc-analysis
  - sglang-ipc-maca
  locator: simpleIPC.cpp#L92-L199; simpleIPC.cpp#L201-L347; CUDASymmetricMemory.cu#L380-L450; cuda_wrapper.py#L224-L245; test_minimax_allreduce_rms_multigpu.py#L13-L39
  note: simpleIPC parent 逐卡检查 unifiedAddressing、computeMode==mcComputeModeDefault、mcDeviceCanAccessPeer 双向；全 peer 连通时 mcDeviceEnablePeerAccess(a,b,0)，并用 mcMalloc + mcIpcGetMemHandle 写 shared memory struct，用 mcEventCreate(..., mcEventDisableTiming|mcEventInterprocess) + mcIpcGetEventHandle 共享事件；child 用 mcIpcOpenMemHandle(..., mcIpcMemLazyEnablePeerAccess) 打开所有句柄、mcIpcOpenEventHandle 打开事件，在每轮 mcStreamWaitEvent + kernel + mcEventRecord 后用 shared-memory sense barrier 同步，最后 mcIpcCloseMemHandle。mcPytorch 普通缓存分配器 shareIpcHandle 用 shareable handle version 字节 + cudaIpcGetMemHandle；expandable segment 则走序列化 fd/fabric handle，接收端 cudaIpcOpenMemHandle(..., cudaIpcMemLazyEnablePeerAccess)。MACA 分支的 CUDASymmetricMemory 用 mcExtMallocWithFlags(finegrained) + cudaIpcGetMemHandle，而非 cuMemCreate/map_block；但注意 mcoplib 实测记录 MACA 的 mcIpcOpenMemHandle 需 flags=0（vLLM-metax wrapper 对应传 mcIpcMemLazyEnablePeerAccess=0），而 SGLang 的 dcp_peer_merge_maca.py 自建 MacaRT 直调 libmcruntime；二者差异需按目标 SDK 验证。
- id: multi-process-and-multi-gpu
  kind: code
  section: 多进程与单进程多卡模型
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-ipc-parent
  - sample-single-multi
  - sample-mpi-multi
  locator: singleProcessMultiGpus.cpp#L152-L326; simpleMultiGpusProcess.cpp#L58-L163; simpleIPC.cpp#L201-L347
  note: singleProcessMultiGpus 是单进程多卡：mcclCommInitAll + mcclGroupStart/Send/Recv/Broadcast 做根卡分发与汇聚，每卡独立 mcStreamCreate 与 kernel 化简；simpleMultiGpusProcess 是 MPI 多进程但每个 MPI rank 只按 i/streams_per_device 做本地 mcSetDevice、流并发 vectoradd（未见 mccl 通信调用，实际多卡通信样本以 singleProcessMultiGpus 更完整）；simpleIPC 每进程一卡，通过 shared memory 传 IPC mem/event handle，并用 CPU atomic sense barrier 防止 sibling 抢跑覆盖 event。
- id: boundaries-and-counterexamples
  kind: doc
  section: 边界、陷阱与未验证项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-soma
  - mcpt-alloc-config
  - vllm-metax-ipc-flags
  - mop-ipc-flag
  - mop-ipc-analysis
  - sglang-peer-kv-helpers
  locator: soma.cpp#L93-L99; CUDAAllocatorConfig.cpp#L8-L24; cuda_wrapper.py#L224-L232; test_minimax_allreduce_rms_multigpu.py#L13-L16
  note: soma 在不支持 memory pools 的设备上打印提示并返回 0（不报错）；expandable_segments 在 MACA 上若非 2MiB 页会静默关闭；IPC 方面，vLLM-metax wrapper 对 mcIpcOpenMemHandle 传 0，SGLang MacaRT 与 mcoplib custom_all_reduce 走兼容名并传 1，mcoplib 测试注释记录 MACA 的 cudaIpcCloseMemHandle 跨进程会死锁、旧分析文档记录 cudaIpcOpenMemHandle 返回 mcErrorInvalidValue（历史/环境相关），这些冲突未在目标机器复核；SGLang peer_kv 要求所有 rank 的 MACA_VISIBLE_DEVICES/CUDA_VISIBLE_DEVICES、granularity、可达 peer 集合一致，且映射生命周期由 weakref.finalize 与 torch.cuda.synchronize 保护。
---
# MACA 内存池与 IPC：pinned/unified、SOMA、VMM 与 P2P 句柄

**直接结论**：MACA Runtime 侧有两层内存体系：**legacy/显式 API**（`mcMalloc`/`mcMallocHost`/`mcMallocManaged`/`mcMemPoolCreate`+`mcMallocFromPoolAsync`/`mcIpcGetMemHandle`）和**框架封装的流有序/虚拟内存体系**（PyTorch caching allocator、`mcMallocAsync`、`mcMemCreate`/`mcMemAddressReserve`/`mcMemMap`/`mcMemExportToShareableHandle`）。前者在 `maca-samples` 中可直接复核；后者在 `mcPytorch`/`vLLM-metax`/`SGLang` 中决定在线服务的显存复用、sleep/wake、跨进程 KV 共享与 P2P 行为。所有结论均为固定源码审计，**未上机**。

## 主机 pinned、managed 与可映射分配

- **Pinned host**：`maca-samples/0_Introduction/pinnedMemory/pinnedMemory.cpp:31-119` 用 `mcMallocHost` 分配两块 host buffer，`mcMalloc` 分配 device buffer，H2D 用同步 `mcMemcpy`、D2H 用 `mcMemcpyAsync(..., 0)` + `mcDeviceSynchronize`，最后 `mcFreeHost`；README 明确该样例不含与 `malloc` 的性能比较（`maca-samples/0_Introduction/README.md:21-22`）。
- **Unified managed**：`maca-samples/0_Introduction/unifiedMemory/unifiedMemory.cpp:51-146` 用 `mcMallocManaged` 分配 A/B/C，host 端直接随机初始化并 launch kernel，`mcDeviceSynchronize` 后做 `fabs(...) <= 1e-5` 校验，释放用 `mcFree`（不是 `mcFreeHost`）。仓库中没有 `mcMemPrefetchAsync`/`mcMemAdvise` 的样例或框架调用证据。
- **PyTorch 主机分配器**：`mcPytorch/aten/src/ATen/cuda/CachingHostAllocator.cpp:73-162` 默认 `cudaHostAlloc`（MACA 经 cu-bridge 映射到 `mc*`），开启 `pinned_use_cuda_host_register` 时走 `allocWithCudaHostRegister`；后者用 `malloc` + 并行预触页 + `cudaHostRegister`（`mcPytorch/aten/src/ATen/cuda/CachingHostAllocator.cpp:222-282`），释放按分配时记录的路径成对调用 `cudaHostUnregister` 或 `cudaFreeHost`。注意：不要混用两种分配/释放路径（`free_block_slowpath` 按 `use_host_register` 表决定释放方式）。
- **符号映射**：`vLLM-metax/vllm_metax/distributed/device_communicators/cuda_wrapper.py:108-125` 把 `cudaHostRegister`/`cudaHostUnregister` 映射到 `mcHostRegister`/`mcHostUnregister`；MACA 暴露原始状态码接口，调用方可回退 pageable（`vLLM-metax/vllm_metax/distributed/device_communicators/cuda_wrapper.py:238-245`）。

## 流有序内存池 SOMA 与 async 生命周期

`soma` 样例完整展示了 stream-ordered allocator（SOMA）的最小生命周期（`maca-samples/0_Introduction/soma/soma.cpp:74-150`）：

1. `mcDeviceGetAttribute(&deviceSupportsMemoryPools, mcDeviceAttributeMemoryPoolsSupported, device)`；为 0 时打印提示并 `return 0`（不报错）。
2. 填 `mcMemPoolProps`：`allocType = mcMemAllocationTypePinned`、`handleTypes = mcMemHandleTypeNone`、`location.id = device`、`location.type = mcMemLocationTypeDevice`。
3. `mcMemPoolCreate(&memPool, &poolProps)`；用 `mcMallocFromPoolAsync(&A_d, bytes, memPool, stream)` 分配 A/B/C。
4. 同一 stream 上 `mcMemcpyAsync` H2D → kernel → D2H，然后立刻 `mcFreeAsync(A_d, stream)` 等；`mcStreamSynchronize(stream)` 后再校验，最后 `mcStreamDestroy` + `mcMemPoolDestroy`。

`asyncExec` 进一步展示不显式建池的默认行为：循环内 `mcMallocAsync(..., NULL)`、`mcMemcpyAsync(..., NULL)`、kernel、D2H、`mcFreeAsync(..., NULL)`，循环结束后只做一次 `mcStreamSynchronize(NULL)`（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-76`）。

**PyTorch 的 async allocator 规则**（`mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:16-140`）：

- 明确的注释规则：捕获期间对「非捕获 `cudaMallocAsync` 分配的指针」调用 `cudaFreeAsync` 是非法的；Python 析构时机不可控，因此分配器记录指针是否 captured，并在捕获期把非捕获释放延迟到 `notifyCaptureEnded`。
- 侧流释放：若指针在多个 stream 使用，分配器用 dummy unifying stream 与所有 usage stream 同步后再 `cudaFreeAsync`，避免只认最后一个 usage stream 的限制。
- 该 allocator 明确不支持 `shareIpcHandle`/`getIpcDevPtr`/`recordHistory` 等（`mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:630-660`），需要 IPC 共享时不能依赖 MallocAsync backend。
- `MemPool` 的 id 体系区分用户 pool（`graph_pool_handle`，`{0, uid}`）与自动 graph pool（`{uuid, 0}`），构造时 `createOrIncrefPool`，析构时 `releasePool` + `emptyCache`（`mcPytorch/aten/src/ATen/cuda/MemPool.cpp:1-70`）。

## VMM 预留、物理创建、映射与解映射

所有 VMM 路径共享同一调用顺序：

```text
cuMemGetAllocationGranularity(prop, option) -> granularity
cuMemAddressReserve(&va, size_aligned, alignment, hint, flags)   # 只占 VA
cuMemCreate(&handle, size_aligned, &prop, 0)                      # 物理/设备 handle
cuMemMap(va, size, 0, handle, 0)                                  # VA -> handle
cuMemSetAccess(va, size, &access_desc, 1)                         # 设备读写权限
...
cuMemUnmap(va, size); cuMemRelease(handle); cuMemAddressFree(va, size)
```

**maca-samples 缺样例但框架真实使用**：固定 `maca-samples` 中没有 VMM 样例；真实序列出现在以下三处：

- **PyTorch ExpandableSegment**（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:300-420`）：设计注释说明 VMM 把物理 `cuMemCreate` 与虚拟 `cuMemAddressReserve` 分离，再 `cuMemMap`/`cuMemSetAccess`；构造时按 `totalGlobalMem + totalGlobalMem/8` 预留 VA，小池 2MiB、大池 20MiB 页；`map` 中先试 FABRIC handle 不行再落 POSIX fd，`prop.requestedHandleTypes` 取决于 `TORCH_CUDA_EXPANDABLE_SEGMENTS_IPC` 与 handle type（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:422-494`）。
- **共享/导入**：`share()` 写 `ShareHeader{pid, segment_size, num_handles}` 并逐个 `cuMemExportToShareableHandle`（POSIX fd 或 `CUmemFabricHandle`）；`fromShared()` 用 `pidfd_open`/`pidfd_getfd` 取 fd 后 `cuMemImportFromShareableHandle`，再 `mapAndSetAccess`（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:510-639`）。`unmapHandles()` 先同步 stream/device 再 `cuMemUnmap`+`cuMemRelease`，因为 unmap/release 不保证同步（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:703-720`）。
- **MACA 特有限制**：设计注释写明 `cudaDeviceEnablePeerAccess` 对 `cuMemMap` 分配无效，需要显式 `cuMemSetAccess`；`CUDAAllocatorConfig.cpp` 的 MACA 段在启用 `expandable_segments` 时检查 granularity，非 2MiB 会警告并关闭（`mcPytorch/c10/cuda/CUDAAllocatorConfig.cpp:8-24`、`mcPytorch/c10/cuda/CUDAAllocatorConfig.cpp:112-122`）。
- **vLLM-metax cumem_allocator**（`vLLM-metax/csrc/cumem_allocator.cpp:119-263`、`vLLM-metax/csrc/cumem_allocator.cpp:323-451`、`vLLM-metax/csrc/cumem_allocator.cpp:454-571`）：`my_malloc` 以 minimum granularity 对齐 size → `cuMemAddressReserve` → 分配 Python 侧记录 tuple `(device, size, d_mem, handle)` → `create_and_map`（`cuMemCreate`，必要时从 fabric 回退 POSIX fd，再 `cuMemMap`/`cuMemSetAccess`）；`my_free` 回调 Python 取回 handle，`unmap_and_release`（`cuMemUnmap` + `cuMemRelease`）后 `cuMemAddressFree`。MACA 使用 `libruntime_cu.so` 兼容库加载 `cuMem*` 符号（`mcPytorch/c10/cuda/driver_api.cpp:13-34`）。

## vLLM-metax cumem 睡眠模式与跨进程共享

`vLLM-metax/vllm_metax/device_allocator/cumem.py` 把 cumem 接成可睡眠的 pluggable allocator：

- **初始化**：尝试导入 `vllm_metax.cumem_allocator` 的 `init_module/python_create_and_map/python_unmap_and_release`，并加载 `cumem_allocator` 共享库与 `CudaRTLibrary`；不可用时 `cumem_available=False`（`vLLM-metax/vllm_metax/device_allocator/cumem.py:36-90`）。
- **sleep/discard/wake_up**：`sleep(offload_tags)` 对匹配 tag 的分配先 `cudaMemcpy` 到 pinned CPU tensor，再 `unmap_and_release` 并把 `is_asleep=True`；不匹配的分配只 unmap 丢弃；`wake_up` 对 asleep 分配 `create_and_map` 并回拷 CPU backup；`discard` 不备份直接 unmap；后两者都会在策略冲突时警告但保留既有策略（`vLLM-metax/vllm_metax/device_allocator/cumem.py:237-369`）。
- **pool/cudagraph 上下文**：`use_memory_pool(tag)` 创建 `torch.cuda.memory.MemPool(CUDAPluggableAllocator)`，若 `expandable_segments` 开启则临时关闭并在 finally 恢复完整配置串（避免 torch 重置其他配置）；`cudagraph_pool()` 维护独立 `cudagraph` tag 池并 yield pool id，注释说明 `capture_begin` 会路由分配到此池、无需 `use_memory_pool`（`vLLM-metax/vllm_metax/device_allocator/cumem.py:370-456`）。
- **释放竞争**：`_python_free_callback` 在 unmap 前调用 `torch.accelerator.synchronize`，注释解释 pluggable allocator 不像普通 caching allocator 那样延迟回收，不 sync 会让在途 kernel（如权重加载的临时张量）与 `cuMemUnmap` 竞争并出现 `CUDA_ERROR_ILLEGAL_ADDRESS`（`vLLM-metax/vllm_metax/device_allocator/cumem.py:208-235`）。
- **sleep backend**：`MacaMemBackend.suspend(level)` 在 level 1 对 `("weights","runtime","cudagraph")` 睡眠，level>1 只对 `("runtime","cudagraph")` 睡眠；`resume` 调 `wake_up`；`preserves_communicators()` 返回 True（`vLLM-metax/vllm_metax/device_allocator/sleep_mode_backend.py:29-77`）。
- **跨进程 VMM alias**：SGLang `PeerKV` 用同一 VMM 顺序把每个 DCP owner 的物理 chunk 映射到同一个连续 VA 区：`mcMemCreate` + `mcMemExportToShareableHandle(POSIX fd)`，`exchange_posix_fds` 交换后 `mcMemAddressReserve(world*stride)`，每个 owner `mcMemImportFromShareableHandle` + `mcMemMap(address, size, 0, handle, 0)` + `mcMemSetAccess`；退出时先 `torch.cuda.synchronize` 再 unmap，并用 `weakref.finalize` 绑定到 storage 生命周期（`sglang/python/sglang/srt/layers/dcp/peer_kv.py:105-170`）。前置探测要求所有 rank 的可见设备环境变量、granularity、P2P clique 一致（`sglang/python/sglang/srt/layers/dcp/peer_kv.py:36-78`）。

## IPC 句柄、事件与 P2P 启用

**maca-samples simpleIPC 协议**（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:92-199`、`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:201-347`）：

- parent 遍历设备，跳过 `!prop.unifiedAddressing`、`computeMode != mcComputeModeDefault` 以及双向 `mcDeviceCanAccessPeer` 不成立的卡；对全连通集合调用 `mcDeviceEnablePeerAccess(a, b, 0)` 与反向；用 `mcMalloc(DATA_SIZE)` 分配每卡 buffer，`mcIpcGetMemHandle` 写入共享内存结构，并用 `mcEventCreate(&event, mcEventDisableTiming | mcEventInterprocess)` + `mcIpcGetEventHandle` 共享事件；随后 `spawnProcess` 每卡一个子进程。
- child 用 `mcSetDevice(shm->devices[id])`、`mcStreamCreateWithFlags(..., mcStreamNonBlocking)`；对每个 rank `mcIpcOpenMemHandle(&ptr, handle, mcIpcMemLazyEnablePeerAccess)` 与 `mcIpcOpenEventHandle(&event, ...)`；每轮 `bufferId=(i+id)%procCount`，`mcStreamWaitEvent` → `simpleKernel<<<...>>>` → `mcEventRecord` → shared-memory sense barrier；最后 wait 自己的事件、D2H 校验、`mcIpcCloseMemHandle` 与 `mcEventDestroy`。
- 样例注释明确：IPC 需要 unifiedAddressing；MACA fork 后若无 exec 支持有限，但 `spawnProcess` 总会 exec；启用 peer access 不是 IPC 必需，但会提前建立 peer 状态。

**框架 IPC/VMM 句柄**：

- PyTorch 普通缓存池 `shareIpcHandle` 输出版本字节 + `SHAREABLE_CUDA_MALLOC` + `cudaIpcGetMemHandle`；expandable segment 输出 `SHAREABLE_CUDA_EXPANDABLE_SEGMENT` 加序列化 fd/fabric handle（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:2045-2068`）。接收端 `cudaIpcOpenMemHandle(..., cudaIpcMemLazyEnablePeerAccess)` 或 `ExpandableSegment::fromShared`（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:4417-4425`）。
- MACA 分支的 `CUDASymmetricMemory` 不走 `cuMemCreate`/`map_block`：它用 `mcExtMallocWithFlags(finegrained)` + `cudaIpcGetMemHandle`，释放用 `mcIpcCloseMemHandle` + `mcFree`；multicast 初始化在 MACA 上跳过最终 `map_block`（`mcPytorch/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:402-410`、`mcPytorch/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:436-440`、`mcPytorch/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:639-642`）。
- SGLang `dcp_peer_merge_maca.py` 用自建 `MacaRT` 直接 `ctypes.CDLL(/opt/maca/lib/libmcruntime.so)`，把 `cudaIpcGetMemHandle` 参数替换为 10×uint64 的 `MacaHandle`，并在 `close()` 用 `mcIpcCloseMemHandle`；工作区只在 capture 外创建，已有 workspace 保持地址稳定，capture 内命中缓存则复用（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:17-28`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:66-105`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:144-168`）。

## 多进程与单进程多卡模型

- **单进程多卡（mccl）**：`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:152-326` 用 `mcclCommInitAll(comms, nranks, devs)` 建通信域，`mcclGroupStart/Send/Recv` 从 rank 0 向各卡分发数据，各卡 `mcStreamCreate` 后启 kernel，再 `mcclGroupStart/Send/Recv` 汇聚，最后 `mcclBroadcast` 参数回各卡；host 侧在 `mcSetDevice(devs[i])` 后 `mcStreamSynchronize(s[i])` 等待 mccl 流。
- **MPI 多进程**：`maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:58-163` 每个 MPI rank 按 `i / streams_per_device` 调用 `mcSetDevice`，创建流并 `mcMemcpyAsync`/kernel；源码中实际未见 `mccl*` 调用，属于「多进程本地流并发」样例而非跨卡集合通信样例（README 的 distributed 描述需按源码实际判断）。
- **IPC 多进程**：`simpleIPC` 每进程一卡，经 shared memory 共享 `mcIpcMemHandle_t`/`mcIpcEventHandle_t` 与 CPU sense barrier；这要求进程间共享内存 slab 大小与结构布局一致（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:53-90`、`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:212-219`）。

## 边界、陷阱与未验证项

- **`mcIpcOpenMemHandle` flag 差异（重要）**：vLLM-metax `CudaRTLibrary.cudaIpcOpenMemHandle` 明确传 `mcIpcMemLazyEnablePeerAccess = 0`，并在注释保留 `cudaIpcMemLazyEnablePeerAccess = 1` 对照（`vLLM-metax/vllm_metax/distributed/device_communicators/cuda_wrapper.py:224-236`）；mcoplib 多卡测试注释写「CUDA uses 1, but MACA's mcIpcOpenMemHandle takes 0」（`mcoplib/unit_test/test_minimax_allreduce_rms_multigpu.py:37-39`）。但同一测试还记录「MACA's cudaIpcCloseMemHandle deadlocks cross-process, process exit reclaims them」，因此每个 shape 用新 workspace 且不关闭旧句柄（`mcoplib/unit_test/test_minimax_allreduce_rms_multigpu.py:13-16`）；旧分析文档则记录 `cudaIpcOpenMemHandle` 返回 `mcErrorInvalidValue`（`mcoplib/docs/minimax_allreduce_rms_qk_analysis.md:1305-1314`）。这三处是不同时期/不同调用路径（mc* 直调 vs cuda* shim）的记录，**不可互相覆盖**；使用 IPC 前应在目标 SDK/机器上复核 flag 与关闭行为。
- **SOMA/expandable 的静默退化**：`soma` 在不支持 memory pools 的设备上直接返回成功；MACA 上 `expandable_segments` 在非 2MiB 页时被静默关闭并只发 warning；依赖 expandable segment 做 IPC 时可能落回普通池或失败。
- **MallocAsync 不支持 IPC**：`CUDAMallocAsyncAllocator` 对 `shareIpcHandle` 等直接 TORCH_CHECK，见 `mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:630-660`。
- **释放前同步**：ExpandableSegment 的 unmap 与 vLLM cumem 的 free callback 都显式同步 stream/device（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:703-720`、`vLLM-metax/vllm_metax/device_allocator/cumem.py:208-235`），不要假设 `cuMemUnmap`/`cuMemRelease` 自带同步。
- **未验证**：未在 C500/C550/C600U 上运行上述 VMM/IPC/sleep 路径；未测 `mcMallocManaged` 的迁移/预取行为；未验证 `mcMallocHostMapped`/`mcExtMallocWithFlags` 在当前 SDK 的可用性；`simpleMultiGpusProcess` 未覆盖跨卡通信。相关运行时 API 见 [Runtime API 调用顺序](runtime-api-overview.md) 与 [内存管理 API](../apis/memory-management.md)，图捕获与图私有池见 [mcGraph 捕获与重放](mcgraph-capture-replay-update-and-cross-stream.md)，可复现调用序列见 [示例](../examples/mcgraph-and-mcrtc-runtime-examples.md)。
