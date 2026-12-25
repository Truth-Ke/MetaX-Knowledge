---
type: Guide
title: SGLang v0522 编译入口与分段后端（MetaX fork）
description: 基于 MetaX-MACA/sglang 固定提交 dab23465（release/v0.5.22）说明两条 torch.compile 入口、动态维标注、编译参数、SGLangBackend 图切分、分段解释器与 CUDAPiecewiseBackend CUDA Graph 捕获。
tags:
- task.implementation
- task.lookup
- topic.compilation
- topic.graph_execution
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: compile-entry
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/compile.py#L150-L242
  locator: python/sglang/srt/compilation/compile.py#L150-L242
  role: implementation
- key: compile-dyn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/compile.py#L105-L148
  locator: python/sglang/srt/compilation/compile.py#L105-L148
  role: implementation
- key: decoration-note
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14
  locator: python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14
  role: implementation
- key: decoration-patch
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L42-L83
  locator: python/sglang/srt/compilation/torch_compile_decoration.py#L42-L83
  role: implementation
- key: compile-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L634-L645
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L634-L645
  role: constraint
- key: backend-make
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L35-L79
  locator: python/sglang/srt/compilation/backend.py#L35-L79
  role: implementation
- key: backend-cache
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L82-L115
  locator: python/sglang/srt/compilation/backend.py#L82-L115
  role: implementation
- key: backend-split
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L230-L273
  locator: python/sglang/srt/compilation/backend.py#L230-L273
  role: implementation
- key: backend-interp
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L279-L350
  locator: python/sglang/srt/compilation/backend.py#L279-L350
  role: implementation
- key: backend-class
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L371-L478
  locator: python/sglang/srt/compilation/backend.py#L371-L478
  role: implementation
- key: piecewise-backend
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/cuda_piecewise_backend.py#L49-L231
  locator: python/sglang/srt/compilation/cuda_piecewise_backend.py#L49-L231
  role: implementation
aliases:
- SGLang v0522 torch.compile
- sglang torch compile backend
- SGLang piecewise backend
- SGLang CUDAPiecewiseBackend
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: v0522-compile-entry
  kind: code
  section: 两条编译入口与动态维标注
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - compile-entry
  - compile-dyn
  - decoration-note
  - decoration-patch
  locator: python/sglang/srt/compilation/compile.py#L150-L242; python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14,L42-L83
  note: 文件头注释区分两条路径：decode-Full 的 patch_model 用 torch.compile(torch.no_grad()(model.forward), mode=SGLANG_TORCH_COMPILE_MODE 默认 max-autotune-no-cudagraphs, dynamic 仅 hip 且 SGLANG_TORCH_DYNAMIC_SHAPE) 包装并切换 BaseFusedOp；prefill-tc_piecewise 不走 patch_model 而走 compile.py 的 install_torch_compiled。install_torch_compiled 推断/接收 dynamic_arg_dims，按参数名标 dim~0（mRoPE positions 用最后一维）并标记 ForwardBatch 张量字段，先 remove_from_cache，再 torch.compile(bound, fullgraph=fullgraph, backend=backend_factory)；trampoline 仅在 is_in_tc_piecewise_cuda_graph() 为真时触发懒编译，否则执行原始 forward。
- id: v0522-compile-config
  kind: code
  section: 编译参数与配置
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - compile-args
  - decoration-patch
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L634-L645; python/sglang/srt/compilation/torch_compile_decoration.py#L71-L83
  note: Exec 参数字段 enable_torch_compile 默认 False 且标注 Experimental feature；enable_torch_compile_debug_mode 默认 False；torch_compile_max_bs 默认 32。set_torch_compile_config 打开 inductor coordinate_descent_tuning、triton.unique_kernel_names、fx_graph_cache，并把 dynamo cache_size_limit/accumulated_cache_size_limit 设为 1024 后 monkey_patch_torch_compile。
- id: v0522-piecewise-backend
  kind: code
  section: SGLangBackend 分段与 CUDA Graph 捕获
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - backend-make
  - backend-cache
  - backend-split
  - backend-interp
  - backend-class
  - piecewise-backend
  locator: python/sglang/srt/compilation/backend.py#L35-L79,L82-L115,L230-L273,L279-L350,L371-L478; python/sglang/srt/compilation/cuda_piecewise_backend.py#L49-L231
  note: SGLangBackend 在 __call__ 中按 CompilationConfig.split_ops 调 split_graph 切 FX 图（split op 独占子图，keep_original_order=True）；CompilerManager 将缓存写入 sglang_compile_cache.py；PiecewiseCompileInterpreter 对非 splitting 子图用 compiler_manager.compile 预编译（make_compiler 支持 eager/inductor，未知报错），再经 make_backend 选择当前平台 piecewise backend（平台 hook 优先，缺省回退 XPU/NPU/CUDAPiecewiseBackend）；CUDAPiecewiseBackend 按 compile_sizes/cudagraph_capture_sizes 维护 ConcreteSizeEntry，对 shape 编译并按需捕获 torch.cuda.CUDAGraph，debug 模式核对输入地址，replay 时走 graph_pool_replay_scope。
- id: v0522-pin-boundary
  kind: code
  section: 适用范围与边界
  scope:
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
    platforms: unknown
  evidence:
  - decoration-note
  - compile-args
  locator: python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14; python/sglang/srt/arg_groups/fields/exec_.py#L634-L645
  note: 仅固定 MetaX-MACA/sglang 提交 dab23465（release/v0.5.22-rc1）源码事实；不覆盖 cr1 或上游 SGLang，不含运行基准；平台 scope 为 unknown，未按 SKU 声明支持或性能。
---
## 两条编译入口与动态维标注

固定来源为 `MetaX-MACA/sglang` 提交 `dab234654b0630d30c7041d0239154188b20c35c`（`release/v0.5.22` / `v0.5.22-rc1`）。`torch_compile_decoration.py` 文件头明确区分两条路径（[torch_compile_decoration.py:1-14](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14)）：

- **decode-Full 路径 `patch_model`**：`enable_compile` 为真时先递归切换 `BaseFusedOp.enter_torch_compile/leave_torch_compile`，再 `yield torch.compile(torch.no_grad()(model.forward), mode=os.environ.get("SGLANG_TORCH_COMPILE_MODE", "max-autotune-no-cudagraphs"), dynamic=_is_hip and get_bool_env_var("SGLANG_TORCH_DYNAMIC_SHAPE"))`；否则 yield 原始 `model.forward`（[torch_compile_decoration.py:42-68](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L42-L83)）。`set_torch_compile_config` 设置 inductor `coordinate_descent_tuning=True`、`triton.unique_kernel_names=True`、`fx_graph_cache=True`，把 dynamo `cache_size_limit`/`accumulated_cache_size_limit` 设为 1024，并调用 `monkey_patch_torch_compile`（[torch_compile_decoration.py:71-83](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L71-L83)）。
- **prefill-tc_piecewise 路径 `install_torch_compiled`**：文件头注释说明 prefill-tc_piecewise 不使用 `patch_model`，而是走 `compile.py` 的 `install_torch_compiled`（[torch_compile_decoration.py:9-13](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/torch_compile_decoration.py#L1-L14)）。`install_torch_compiled` 默认 `fullgraph=True`，由 `_infer_dynamic_arg_dims_from_annotations` 从 `Tensor`/`IntermediateTensors` 注解推断动态维（推断为空则要求显式 `dynamic_arg_dims`）；首次编译前按参数名标记 dim 0（`positions`/`position_ids`/`mrope_positions` 标最后一维 `-1`），并标记 `ForwardBatch` 的张量字段（[compile.py:105-148](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/compile.py#L105-L148)）。编译时先 `torch._dynamo.eval_frame.remove_from_cache(unbound_fwd.__code__)` 避免跨实例缓存复用，再 `torch.compile(bound, fullgraph=fullgraph, backend=backend_factory)`（默认工厂构造 `SGLangBackend(compile_config, graph_pool)(gm, ex)`）；`trampoline` 只在 `is_in_tc_piecewise_cuda_graph()` 为真时懒编译并调用编译函数，否则显式执行原始未编译 forward（[compile.py:150-242](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/compile.py#L150-L242)）。

## 编译参数与配置

`python/sglang/srt/arg_groups/fields/exec_.py` 中三个字段（[exec_.py:634-645](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L634-L645)）：

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| `enable_torch_compile` | `False` | 用 `torch.compile` 优化模型，标注 `Experimental feature` |
| `enable_torch_compile_debug_mode` | `False` | 打开 torch compile debug mode |
| `torch_compile_max_bs` | `32` | 使用 torch compile 时的最大 batch size |

这些参数只声明开关与上限；实际编译路径见上节。

## SGLangBackend 分段与 CUDA Graph 捕获

- **切图**：`split_graph(graph, ops)` 遍历 FX 节点，遇到 `call_function` 且 `str(node.target)` 在 `split_ops` 中时把该节点分到独立子图 id 并记录为 splitting graph，其余节点归入相邻子图；调用 `torch.fx.passes.split_module.split_module(..., keep_original_order=True)` 保持节点顺序，最后按整数 graph_id 排序返回 `SplitItem` 列表（[backend.py:230-273](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L230-L273)）。
- **预编译与 backend 选择**：`SGLangBackend.__call__` 要求只调用一次，计算/初始化缓存目录，调 `split_graph(graph, self.compile_config.split_ops)`，把非 splitting 子图名交给 `PiecewiseCompileInterpreter`；解释器在 fake mode 下运行，对每个待编译子图调用 `compiler_manager.compile(..., runtime_shape=None)` 预编译动态形状图，再用 `make_backend` 替换子模块（[backend.py:279-350](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L279-L350)、[backend.py:371-478](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L371-L478)）。`make_compiler` 支持 `eager` 与 `inductor`，未知值报 `ValueError`；`make_backend` 先问 `current_platform.get_piecewise_backend_cls()`，缺省时若 XPU/NPU 用对应类，否则回退 `CUDAPiecewiseBackend`（[backend.py:35-79](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L35-L79)）。
- **分段 CUDA Graph**：`CUDAPiecewiseBackend.__init__` 按 `compile_config.get_capture_sizes()` 与 `compile_sizes` 建立 `ConcreteSizeEntry`，记录每个尺寸是否需编译/捕获（注释说明先编译再捕获）；`__call__` 对未命中具体尺寸的输入直接用通用图，命中后按需编译该尺寸、首次正常执行做 warmup，然后创建 `torch.cuda.CUDAGraph()` 并在 `torch.cuda.graph(cudagraph, pool=self.graph_pool, stream=stream)` 中捕获，后续 replay；capture stream 为 None（例如 Dynamo 运行时重编译）时告警并回退 eager；debug 模式检查输入地址一致；最后 graph 输出用 `weak_ref_tensors` 释放原输出引用（[cuda_piecewise_backend.py:49-231](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/cuda_piecewise_backend.py#L49-L231)）。
- **缓存**：`CompilerManager` 将缓存写到 `sglang_compile_cache.py`，`SGLangBackend` 在 rank 0 将 split 后图打印保存为 `computation_graph_<time>.py`；缓存 hash 由 `compiler_manager.compute_hash()` 决定（[backend.py:82-115](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L82-L115)、[backend.py:407-432](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/compilation/backend.py#L407-L432)）。

## 适用范围与边界

- 本卡仅陈述固定提交 `dab23465`（MetaX-MACA/sglang `release/v0.5.22-rc1`）源码事实；不覆盖 `cr1`、其他分支或上游 SGLang 的行为。
- 平台范围记为 `unknown`：源码 pin 不证明任何 SKU 的编译通过、性能收益或 CUDA Graph 兼容性；未在本卡运行编译/基准。
- 通用 PyTorch 机制与上游 vLLM 的用法分别见 [torch.compile](../../shared/concepts/graph-compile/torch-compile.md) 与 [上游 vLLM 的 torch.compile 集成](../../vllm/guides/torch-compile.md)；自定义算子 fake 要求见 [PyTorch 自定义算子与 register_fake](../../shared/concepts/graph-compile/custom-op-fake.md)。

## 相关卡片

- [torch.compile 通用机制](../../shared/concepts/graph-compile/torch-compile.md)
- [PyTorch 自定义算子与 register_fake](../../shared/concepts/graph-compile/custom-op-fake.md)
- [上游 vLLM 的 torch.compile 集成](../../vllm/guides/torch-compile.md)
- [SGLang v0522 卸载与内存占位释放字段](offload-memory-saver.md)
- [版本与仓库差异对照](differences.md)
