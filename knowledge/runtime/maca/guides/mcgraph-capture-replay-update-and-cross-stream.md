---
type: Guide
title: 'mcGraph 捕获、重放、动态更新与跨流 fork/join：MACA 流捕获语义、图私有内存池与在线服务捕获陷阱'
description: '基于固定源码的 mcGraph/MACA Graph 语义卡：maca-samples 的显式节点图与 mcStreamBeginCapture/EndCapture 跨流 fork/join、捕获模式严格性（global/thread_local/relaxed）、mcGraphInstantiate/mcGraphLaunch/mcGraphExecUpdate 边界、图私有内存池与捕获期延迟释放、mcPytorch CUDAGraph 的 MACA 环境开关与版本 workaround、vLLM-metax 解码重放/元数据图与编码器图捕获、SGLang 全套图 runner/glue graph/exec dedup 的禁用原因，以及主机同步、捕获内分配与冻结元数据缓冲区等在线服务陷阱；status draft，源码核验、未上机。'
tags:
- task.implementation
- task.lookup
- task.debugging
- topic.graph_execution
- topic.runtime
- topic.memory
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
- key: sample-graph-scratch
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L89-L159
  locator: 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp
  role: example
- key: sample-graph-capture
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L126
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp
  role: example
- key: sample-graph-readme
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/README.md#L1-L20
  locator: 0_Introduction/graph/UseStreamCapture/README.md
  role: reference
- key: mcpt-graph-h
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAGraph.h#L22-L92
  locator: aten/src/ATen/cuda/CUDAGraph.h
  role: implementation
- key: mcpt-graph-cpp
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAGraph.cpp#L59-L158
  locator: aten/src/ATen/cuda/CUDAGraph.cpp
  role: implementation
- key: mcpt-graph-maca
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAGraph.cpp#L178-L249
  locator: aten/src/ATen/cuda/CUDAGraph.cpp
  role: implementation
- key: mcpt-graph-utils
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAGraphsC10Utils.h#L12-L74
  locator: c10/cuda/CUDAGraphsC10Utils.h
  role: implementation
- key: mcpt-alloc-graph-note
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L109-L140
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-alloc-pool
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L2597-L2664
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-alloc-capture-reuse
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L1733-L1815
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-alloc-maca-policy
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L66-L71
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-alloc-maca-oom
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L1450-L1476
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: mcpt-mempool
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/MemPool.cpp#L1-L70
  locator: aten/src/ATen/cuda/MemPool.cpp
  role: implementation
- key: mcpt-async-alloc
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAMallocAsyncAllocator.cpp#L76-L140
  locator: c10/cuda/CUDAMallocAsyncAllocator.cpp
  role: implementation
- key: vllm-metax-decoder-cg
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/decoder_replay_cudagraph.py#L74-L119
  locator: vllm_metax/models/deepseek_v41/metax/decoder_replay_cudagraph.py
  role: implementation
- key: vllm-metax-meta-graphs
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/specialized_decode/runtime/metadata_graphs.py#L43-L57
  locator: vllm_metax/models/deepseek_v41/metax/specialized_decode/runtime/metadata_graphs.py
  role: implementation
- key: vllm-metax-encoder-cg
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/minimax_m3/common/encoder_cudagraph.py#L62-L74
  locator: vllm_metax/models/minimax_m3/common/encoder_cudagraph.py
  role: constraint
- key: vllm-metax-vl-cg
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/common/vl_cudagraph.py#L91-L120
  locator: vllm_metax/models/deepseek_v41/common/vl_cudagraph.py
  role: constraint
- key: sglang-full-cg
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend/full_cuda_graph_backend.py#L126-L216
  locator: python/sglang/srt/model_executor/runner_backend/full_cuda_graph_backend.py
  role: implementation
- key: sglang-glue-graph
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner/metadata_glue_graph.py#L1-L106
  locator: python/sglang/srt/model_executor/runner/metadata_glue_graph.py
  role: implementation
- key: sglang-dedup
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py#L30-L40
  locator: python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py
  role: implementation
- key: sglang-dedup-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py#L303-L326
  locator: python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py
  role: constraint
- key: sglang-breakable
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py#L89-L106
  locator: python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py
  role: implementation
- key: mop-custom-ar-capture
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_reduce.cu#L174-L208
  locator: op/vllm/custom_all_reduce.cu
  role: implementation
aliases:
- mcgraph stream capture and replay
- mcgraph cross-stream fork join
- mcgraph exec update and graph pool
- maca cuda graph capture pitfalls
- mcgraph 图捕获重放与跨流
claims:
- id: graph-api-and-capture-sequence
  kind: code
  section: 手工节点图与流捕获序列
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-graph-scratch
  - sample-graph-capture
  - sample-graph-readme
  locator: vectorAddGraphFromScratch.cpp#L89-L159; vectorAddGraphOnExistingCode.cpp#L89-L160
  note: maca-samples 两条 Graph 路径：UseGraphApi 用 mcGraphCreate + mcGraphAddMemcpyNode1D/mcGraphAddKernelNode（显式 dependencies 数组）+ mcGraphGetNodes + mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer)) + mcGraphLaunch(graphExec, graphStream)；UseStreamCapture 在 graphStream 上 mcStreamBeginCapture(mcStreamCaptureModeGlobal)，用 forkEvent 与两条 memcpyStream 的 mcMemcpyAsync/mcEventRecord 分叉，再用 mcEventRecord/mcStreamWaitEvent 汇合后 launch kernel 与 D2H memcpy，mcStreamEndCapture(&graph) 后同样 instantiate/launch。样例均未检查 API 返回码，也不打印 errorNode/logBuffer。
- id: capture-modes-and-strictness
  kind: code
  section: 捕获模式与跨线程严格性
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpt-graph-utils
  - mcpt-graph-cpp
  - mcpt-graph-h
  - mop-custom-ar-capture
  locator: CUDAGraphsC10Utils.h#L12-L74; CUDAGraph.cpp#L59-L123; alloc.h#L24-L48; custom_all_reduce.cu#L174-L208
  note: mcStreamBeginCapture 在样例使用 mcStreamCaptureModeGlobal；mcPytorch CUDAGraph::capture_begin 默认 cudaStreamCaptureModeGlobal，Python 层把 global/thread_local/relaxed 映射到三种 cudaStreamCaptureMode，并用 CUDAStreamCaptureModeGuard(cudaThreadExchangeStreamCaptureMode) 在线程级临时切换严格性；capture 必须发生在非默认 stream（CUDAGraph.cpp TORCH_CHECK）。mcoplib custom_all_reduce 分配共享 buffer 时用 cudaStreamCaptureModeRelaxed + cudaThreadExchangeStreamCaptureMode 包裹 cudaMalloc/cudaMemsetAsync/cudaStreamSynchronize，再 cudaIpcGetMemHandle；PyTorch 侧用 CUDAStreamCaptureModeGuard 在线程级临时切换严格性。
- id: cross-stream-fork-join-rules
  kind: code
  section: 跨流 fork/join 与事件依赖
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-graph-capture
  - sglang-breakable
  - mcpt-async-alloc
  - mcpt-graph-cpp
  locator: vectorAddGraphOnExistingCode.cpp#L89-L126; breakable_cuda_graph.py#L103-L180; CUDAMallocAsyncAllocator.cpp#L104-L140
  note: 样例的跨流协议是 graphStream record forkEvent -> 两条 memcpyStream waitEvent + 各自 memcpy/record -> graphStream waitEvent 两个 memcpyEvent -> kernel -> D2H async -> end capture；capture_end 前所有分叉流必须汇合。SGLang breakable graph 的 wait_stream hook 自动记录/汇合 forked streams，并明确 capture_end 在仍有侧流参与时会失败；MACA 上用 torch 的 is_current_stream_capturing 而不是平台专用 cuda-python 绑定。CUDAMallocAsyncAllocator 注释说明所有 stream dependency 必须从 capture 开始流分支并在结束前汇回，并手动在 notifyCaptureAboutToEnd 汇合遗留 free streams。PyTorch capture 使用 beginAllocateToPool 的 filter 以 cudaStreamGetCaptureInfo 的 status 与 capture_id 判定参与捕获的流。
- id: graph-pool-and-capture-allocations
  kind: code
  section: 图私有内存池与捕获期分配
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpt-alloc-graph-note
  - mcpt-alloc-pool
  - mcpt-alloc-capture-reuse
  - mcpt-mempool
  - mcpt-alloc-maca-policy
  - mcpt-alloc-maca-oom
  locator: CUDACachingAllocator.cpp#L109-L140; CUDACachingAllocator.cpp#L2597-L2664; CUDACachingAllocator.cpp#L1733-L1815; MemPool.cpp#L1-L70
  note: 捕获烘焙地址，PyTorch 把捕获期分配路由到图私有池并在图存活期间不归还给默认池；beginAllocateToPool/endAllocateToPool/releasePool 以 use_count 管理池生命周期；free markers/图 DAG 前驱判定允许在捕获期安全复用块。MACA 特有 PYTORCH_GRAPH_MEM_POLICY_DEFAULT 环境变量切换 OOM 时是否在 captures_underway 非空时尝试 release_available_cached_blocks/release_cached_blocks（1450-1476）。MemPool 构造增加 use_count，图与用户 pool 可共享；graph_pool_handle 产生用户 pool id。
- id: instantiate-replay-and-exec-update
  kind: code
  section: Instantiate/Replay 与 Exec 更新
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-graph-scratch
  - sample-graph-capture
  - mcpt-graph-cpp
  - mcpt-graph-maca
  - sglang-dedup
  - sglang-dedup-maca
  locator: vectorAddGraphFromScratch.cpp#L143-L159; CUDAGraph.cpp#L160-L249; cuda_graph_dedup_mixin.py#L30-L40
  note: 样例在 capture 后统一 mcGraphInstantiate + mcGraphLaunch，再 mcGraphExecDestroy/mcGraphDestroy；固定源码树中未见 mcGraphExecUpdate 调用。PyTorch instantiate 用 cudaGraphInstantiateWithFlags(AutoFreeOnLaunch|UseNodePriority) 或旧签名；MACA 分支用 PYTORCH_DRIVER_VERSION 环境变量（默认 11060）代替 cudaDriverGetVersion，<11040 时 replay 后追加 cudaDeviceSynchronize 规避图拓扑损坏 bug；capture filter 在 MACA 上可用 PYTORCH_DISABLE_CUDAGRAPH_CAPTURE_ID_CHECK 跳过 capture_id 校验。SGLang dedup 用 cudaGraphExecUpdate 在兼容签名组内更新单个 graph_exec，但 build_deduped_cuda_graph() 对 is_maca() 直接返回 None，注释明确 MACA graph capture/replay 必须留在其 PyTorch runtime 内。
- id: serving-capture-pitfalls
  kind: code
  section: 在线服务图捕获陷阱与边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-metax-decoder-cg
  - vllm-metax-meta-graphs
  - vllm-metax-encoder-cg
  - vllm-metax-vl-cg
  - sglang-full-cg
  - sglang-glue-graph
  - sglang-breakable
  locator: decoder_replay_cudagraph.py#L74-L119; metadata_graphs.py#L43-L57; encoder_cudagraph.py#L62-L74; metadata_glue_graph.py#L1-L106; full_cuda_graph_backend.py#L126-L216
  note: vLLM-metax encoder graph 明确 FlashInfer 在 host 读 max_seqlen、TORCH_SDPA 对 CUDA cu_seqlens 调 .tolist()，二者不可捕获；动态 FP8 scaling 的 amax history 是 host 状态也不可捕获。metadata_graphs 只录制 _RECORDABLE_BUILDERS（要求 build 仅做 capture-safe 工作：无 D2H 读、无 pageable H2D 拷贝，写持久 buffer），并在捕获前后 fork 侧流构建元数据；每次 capture 释放并重新记录 buffer 地址。SGLang glue graph 说明 host 写入的 plan 输入会在重放时冻结在捕获值，且失败是静默的（捕获成功、输出正确、accept length 塌缩）；backend 内部同步/读 host 值则使捕获失败并永久回退 eager；两次 warmup 后才捕获。FullCudaGraphBackend 在 warmup 期间 synchronize + tp barrier 并 precarve 测量 pool，捕获期禁止额外分配；shared output buffer 在捕获前分配以避免图内分配变化。
- id: boundaries-and-open-issues
  kind: doc
  section: 边界与未验证项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-graph-readme
  - mcpt-graph-h
  - mcpt-graph-maca
  - sglang-dedup-maca
  - sglang-glue-graph
  locator: README.md#L1-L20; CUDAGraph.h#L22-L92; metadata_glue_graph.py#L12-L31
  note: 未在固定源码中找到 mcGraphExecUpdate 的头文件/示例/框架调用，也未找到 mcStreamGetCaptureInfo 的 C 示例；文中 exec-update 与 capture-info 语义来自 mcPytorch/SGLang 的 cuda* 兼容层，不能当作 mc* 已实测签名。样例不检查返回码、不设置 errorNode/logBuffer 输出；status draft、源码核验、未上机。
---
# mcGraph 捕获、重放、动态更新与跨流 fork/join

**直接结论**：MACA 的图路径有两条：`maca-samples` 展示显式 `mcGraphCreate/mcGraphAdd*` 与 `mcStreamBeginCapture/EndCapture` 两种写法，二者都通过 `mcGraphInstantiate` 生成 `mcGraphExec_t` 再 `mcGraphLaunch`；`mcGraphExecUpdate` 在固定源码树中**没有直接调用证据**，在线框架里唯一可见的 exec-update 路径是 SGLang 对 `cudaGraphExecUpdate` 的封装，并且该 dedup 路径在 MACA 上被显式禁用。图捕获的核心约束不是 API 名称，而是三件事：**捕获只记录设备工作（host 同步/读值会失败或冻结）、分配必须被图私有池托管、跨流必须事件分叉并在结束前汇合**。

## 手工节点图与流捕获序列

`maca-samples` 的两条 Graph 路径都在 `0_Introduction/graph/`，共享 `mcGraphInstantiate`/`mcGraphLaunch`/`mcGraphExecDestroy`/`mcGraphDestroy` 生命周期：

- **显式节点图**（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:89-159`）：`mcStreamCreate(&graphStream)` + `mcGraphCreate(&graph, 0)`；两条 `mcGraphAddMemcpyNode1D`（H2D）作为无依赖根节点；`mcKernelNodeParams` 填 `func/gridDim/blockDim/sharedMemBytes/kernelParams/extra`（源码注释提醒 `kernArgs` 数组的指针写法易错）；`mcGraphAddKernelNode` 以两条 memcpy 节点为依赖；再以 kernel 节点为依赖加 D2H memcpy；`mcGraphGetNodes` 查询节点数并打印；`mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer))`；`mcGraphLaunch(graphExec, graphStream)`；`mcStreamSynchronize` 后销毁。
- **流捕获**（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:89-126`）：在 `graphStream` 上 `mcStreamBeginCapture(graphStream, mcStreamCaptureModeGlobal)`；`mcEventRecord(forkEvent, graphStream)` 作为 fork 点；`mcStreamWaitEvent(memcpyStream1/2, forkEvent)` 把两条 memcpy 流转入捕获；两条 `mcMemcpyAsync` 各自 `mcEventRecord(memcpyEvent1/2, ...)`；`graphStream` 再 `mcStreamWaitEvent` 两个事件汇合；随后在同一捕获内 `vectoradd_float<<<...graphStream>>>` 与 `mcMemcpyAsync(hostC, deviceC, ..., graphStream)`；`mcStreamEndCapture(graphStream, &graph)` 后立刻 `mcGraphInstantiate`。

样例 README 列出的 API 清单与以上调用一致（`maca-samples/0_Introduction/graph/UseStreamCapture/README.md:1-20`）。**重要边界**：两个样例都不检查任何 API 返回码，也不读取 `errorNode`/`logBuffer`；实际封装里必须检查返回码并打印 instantiate 的错误日志，否则失败图会被静默使用。

## 捕获模式与跨线程严格性

`mcStreamCaptureModeGlobal` 在样例中直接出现（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:103`）。在兼容层里三种模式可映射：

- `mcPytorch` 的 `CUDAGraph::capture_begin` 默认 `cudaStreamCaptureModeGlobal`（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.h:29-31`），并强制捕获 stream 不能是默认 stream（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:74-79`）。Python 绑定把 `global`/`thread_local`/`relaxed` 映射到三种 `cudaStreamCaptureMode`（`mcPytorch/torch/csrc/cuda/Graph.cpp:35-54`）。
- `CUDAStreamCaptureModeGuard` 通过 `cudaThreadExchangeStreamCaptureMode` 在线程级临时切换严格性（`mcPytorch/c10/cuda/CUDAGraphsC10Utils.h:12-30`）；`ProcessGroupNCCL` watchdog 用 `ThreadLocal` 允许侧线程查询事件（`mcPytorch/torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:2331-2333`）。
- `mcoplib` 的 custom all-reduce 分配共享 buffer 时以 `cudaStreamCaptureModeRelaxed` 包裹 `cudaMalloc`/`cudaMemsetAsync`/`cudaStreamSynchronize`，然后才 `cudaIpcGetMemHandle`（`mcoplib/op/vllm/custom_all_reduce.cu:174-208`）。

**模式选择规则（基于以上源码形态）**：默认用 `global` 暴露捕获期非法 API；只有明确知道某段辅助工作在侧线程或需要复用已分配 buffer 时，才像 `mcoplib`/`mcPytorch` 那样局部切到 `relaxed` 或 `thread_local`，并在离开作用域时恢复。不要为绕过 capture 报错而全局放松。

## 跨流 fork/join 与事件依赖

跨流捕获的协议在样例、PyTorch/SGLang 注释和 async allocator 注释中一致：

1. 在捕获起始流 `record` 一个事件；
2. 每个侧流 `waitEvent` 该事件（或 `wait_stream`）进入同一 capture；
3. 侧流完成工作后再 `record` 事件；
4. 起始流 `waitEvent` 所有侧流事件；
5. 所有分叉流汇合后才 `mcStreamEndCapture`。

样例确实按此顺序执行（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:103-126`）。SGLang breakable graph 在捕获期间 hook `Stream.wait_stream` 自动记录 fork/join，并明确说明 `capture_end()` 在仍有侧流参与 capture 时会失败，因此在结束每段前自动 join 未汇合流（`sglang/python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py:103-136`）；其平台判断在 MACA 上用 portable torch API 查询捕获状态，而不是平台专用 cuda-python 绑定（`sglang/python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py:89-100`）。

PyTorch 侧还有两个与 fork/join 直接相关的实现细节：

- `beginAllocateToPool` 的 filter 以 `cudaStreamGetCaptureInfo` 的 `status` 与 `capture_id` 判定某流是否属于当前 capture；MACA 分支允许 `PYTORCH_DISABLE_CUDAGRAPH_CAPTURE_ID_CHECK` 跳过 `capture_id` 校验（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:101-112`）。
- `CUDAMallocAsyncAllocator` 的注释记录「dangling free streams」：侧流张量在 rejoin 之后析构会留下 `cudaFreeAsync` 节点在侧流上，形成未汇合工作；分配器在捕获期记录所有 free streams，并在 `notifyCaptureAboutToEnd` 手动汇合（`mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:104-140`、`mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:208-264`）。

## 图私有内存池与捕获期分配

捕获把设备地址固化进图，因此分配器必须保证重放期间这些地址不被别的张量复用。`mcPytorch` 的设计注释与实现给出完整机制：

- **私有池**：捕获期分配从 graph-private pool 满足，图销毁前不把该池的地址 `cudaFree` 回默认池；私有池内分配/释放与捕获期一致，重放按相同顺序复用（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:109-140`）。
- **池生命周期**：`beginAllocateToPool`/`endAllocateToPool` 由 `CUDAGraph::capture_begin/capture_end` 调用；`releasePool` 用 `use_count` 处理多图共享池与用户仍持有输出张量的情况，计数到 0 才允许回收（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:2597-2664`）；`MemPool` 构造/析构对应 `createOrIncrefPool`/`releasePool`，`graph_pool_handle` 生成用户 pool id（`mcPytorch/aten/src/ATen/cuda/MemPool.cpp:1-70`）。
- **捕获期安全复用**：`record_free_markers` 在每个使用过该块的流的当前 terminal 上记录 free marker；`free_safe_blocks_in_capture` 用 `cudaStreamGetCaptureInfo` 与 `cudaGraphNodeGetDependencies` 做反向 DFS，只有 marker 是所有 terminal 的前驱时才把块视为可复用（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:1733-1815`、`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:1822-1950`）。
- **MACA 特有开关**：`PYTORCH_GRAPH_MEM_POLICY_DEFAULT` 存在时，OOM 回退分支允许在 `captures_underway` 非空时释放可用缓存块/全部非分割缓存块；默认分支则要求 `captures_underway.empty()` 才可做这些释放（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:66-71`、`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:1450-1476`）。这意味着在 MACA 上捕获期 OOM 行为会受该环境变量影响，排障时需记录是否设置。

## Instantiate/Replay 与 Exec 更新

**样例路径**：`mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer))` → `mcGraphLaunch(graphExec, graphStream)` → `mcStreamSynchronize` → `mcGraphExecDestroy` → `mcGraphDestroy`（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:143-159`、`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:143-160`）。

**PyTorch 路径**：`capture_end` 调 `cudaStreamEndCapture`，`keep_graph_` 为 false 时立即 `instantiate()` 并销毁 `graph_`；`instantiate()` 在 `has_graph_exec_` 时先销毁旧 exec；MACA 分支不调用 `cudaDriverGetVersion`，而是读 `PYTORCH_DRIVER_VERSION`（默认 `11060`）决定走旧 `cudaGraphInstantiate` 还是 `cudaGraphInstantiateWithFlags(AutoFreeOnLaunch | UseNodePriority)`（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:125-212`）。`replay()` 可在任意 stream 启动 `cudaGraphLaunch(graph_exec_, getCurrentCUDAStream())`；当版本 `< 11040` 时在 launch 后追加 `cudaDeviceSynchronize` 规避旧驱动图拓扑损坏 bug（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:214-249`）。`reset()` 依次 `releasePool`、`cudaGraphDestroy`、`cudaGraphExecDestroy`（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:308-321`）。

**Exec 更新的真实边界**：`mcGraphExecUpdate` 在 `maca-samples`、`mcPytorch`、`vLLM-metax`、`sglang`、`flashattn`、`mcoplib`、`mcFlashMLA`、`McFlashInfer` 固定源码树中**都没有被调用**。SGLang 的 `dedup_update()` 是对 `cudaGraphExecUpdate(graph_exec, raw_graph)` 的封装，且检查 `cudaGraphExecUpdateSuccess`；注册时对同签名图调用它复用 exec（`sglang/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py:30-40`、`sglang/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py:200-234`）。但 `build_deduped_cuda_graph()` 明确说明 dedup 通过平台 CUDA 兼容绑定重放 raw graphs，而 MACA graph capture/replay 必须留在其 PyTorch runtime 内，因此对 `is_maca()` 直接 `return None`（`sglang/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py:303-326`）。因此在本仓可核实的 MACA 语义下，**动态参数/拓扑更新应通过重新捕获或重建图并重新 `mcGraphInstantiate` 完成**；若未来使用 `mcGraphExecUpdate`，需先查目标 SDK 头文件确认签名与错误枚举，不能从 `cudaGraphExecUpdate` 直接外推。

## 在线服务图捕获陷阱与边界

在线服务把「一次捕获、多次重放」推到极限，以下陷阱都有固定源码证据：

1. **主机同步/读值不可捕获**：vLLM-metax 的 MiniMax-M3 编码器图配置直接拒绝 FlashInfer（在 host 读 `max_seqlen`）与 TORCH_SDPA（对 CUDA `cu_seqlens` 调 `.tolist()`），并拒绝动态 FP8 scaling（amax history 是 host 状态）（`vllm-metax/vllm_metax/models/minimax_m3/common/encoder_cudagraph.py:62-74`）；DeepSeek-V4.1 VL 编码器同样拒绝 FLASHINFER/TORCH_SDPA，并把动态 FP8 描述为不可捕获的 host 状态（`vllm-metax/vllm_metax/models/deepseek_v41/common/vl_cudagraph.py:91-120`）。
2. **冻结元数据/主机写入静默失效**：SGLang `MetadataGlueGraph` 文档指出：若 backend 的 prep 在 host 上算值，捕获只记录设备 op，host 输入会在重放时冻结为捕获时值；失败是**静默的**（捕获成功、输出正确、accept length 塌缩），调用方必须在路由前禁用（例如 DFlash-family spec 被强制关闭 glue graph）；若 prep 内部同步/读 host 值，则捕获抛错并永久回退 eager；捕获前跑 `NUM_WARMUP=2` 把 Triton JIT/autotune 排除在外（`sglang/python/sglang/srt/model_executor/runner/metadata_glue_graph.py:1-32`、`sglang/python/sglang/srt/model_executor/runner/metadata_glue_graph.py:65-106`）。
3. **录制范围必须限定 capture-safe 工作**：vLLM-metax `AttnMetadataCudaGraphs` 把可录制 builders 限定在 `_RECORDABLE_BUILDERS`，注释要求其 `build()` 在 uniform decode 下只做 capture-safe 工作「no device-to-host reads, no pageable host-to-device copies」并写持久 buffer；`capture()` 先在全局图池外 eager build 一次 warm 懒分配/编译，再在 `capture_pool` + `torch.cuda.graph` 内录制，并把返回的 metadata 对象快照保存供重放复用；`_forked_build` 用侧流并行构建并以 main stream wait 汇合（`vllm-metax/vllm_metax/models/deepseek_v41/metax/specialized_decode/runtime/metadata_graphs.py:43-57`、`vllm-metax/vllm_metax/models/deepseek_v41/metax/specialized_decode/runtime/metadata_graphs.py:150-183`、`vllm-metax/vllm_metax/models/deepseek_v41/metax/specialized_decode/runtime/metadata_graphs.py:185-248`）。
4. **捕获期分配与共享输出池**：SGLang `FullCudaGraphBackend.capture_one` 在两次 warmup 中 `synchronize()` + `tp_group.barrier()`，用 `GraphPoolPrecarve` 先测量再 mint 图池；捕获前分配可复用输出 buffer，捕获内把输出拷贝回该 buffer 以保持地址稳定；捕获用 `torch.cuda.graph(cuda_graph=graph, pool=self._pool, stream=self._capture_stream)`（`sglang/python/sglang/srt/model_executor/runner_backend/full_cuda_graph_backend.py:159-216`）。
5. **重放图共享 graph pool 的前置条件**：vLLM-metax `DecoderReplayCudaGraphManager` 只在模型图 eager break 内复用 model graph 的 graph pool 空闲块；若存在早期 aux hidden states 则必须让 replay graph 使用自己的 pool（`stream=None`），否则会与模型图存活张量重叠（`vllm-metax/vllm_metax/models/deepseek_v41/metax/decoder_replay_cudagraph.py:74-106`）。重放前用 `torch.index_select(..., out=buf[:num_rows])` 把动态输入拷入固定 buffer 再 replay（`vllm-metax/vllm_metax/models/deepseek_v41/metax/decoder_replay_cudagraph.py:108-119`）。

## 边界与未验证项

- **API 名称边界**：固定源码只证明 `mcGraphCreate/mcGraphAddMemcpyNode1D/mcGraphAddKernelNode/mcGraphGetNodes/mcGraphInstantiate/mcGraphLaunch/mcGraphExecDestroy/mcGraphDestroy`、`mcStreamBeginCapture/mcStreamEndCapture`、`mcStreamCaptureModeGlobal`、`mcStreamWaitEvent`/`mcEventRecord`。`mcGraphExecUpdate`、`mcStreamGetCaptureInfo`、`mcThreadExchangeStreamCaptureMode` 的 `mc*` 形式未在样本/框架中出现；相关语义来自 `cuda*` 兼容层与 `mcoplib` 的 `cudaThreadExchangeStreamCaptureMode` 用法（`mcoplib/op/vllm/custom_all_reduce.cu:182-196`）。
- **MACA 环境开关**：`PYTORCH_DRIVER_VERSION`（默认 11060）、`PYTORCH_DISABLE_CUDAGRAPH_CAPTURE_ID_CHECK`（`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:105-112`、`mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:179-187`）与 `PYTORCH_GRAPH_MEM_POLICY_DEFAULT`（`mcPytorch/c10/cuda/CUDACachingAllocator.cpp:66-71`）均是 MACA 专属分支；未在目标机器验证其默认行为。
- **未上机**：本卡全部为固定源码审计；未运行捕获/重放、未验证图拓扑更新、未测量图池内存占用。样例不检查错误码，失败路径与真实 driver 行为需上机复核。相关 API 概览见 [Runtime API 调用顺序](runtime-api-overview.md)，可复现调用序列见 [示例](../examples/mcgraph-and-mcrtc-runtime-examples.md)，内存池细节见 [MACA 内存池与 VMM/IPC](maca-memory-pool-vmm-pinned-unified-and-ipc.md)；`maca-samples` 逐样例审计见 [samples 运行时惯用法](maca-samples-runtime-ipc-graph-mcrtc-and-multigpu-idioms.md)。
