---
type: Guide
title: 上游 vLLM 的 torch.compile 集成（固定 checkout a19af6de）
description: 基于上游 vllm-project/vllm 固定 checkout 提交 a19af6de 说明 CompilationMode 静态接口定义（NONE/STOCK_TORCH_COMPILE/DYNAMO_TRACE_ONCE/VLLM_COMPILE）、CompilationConfig 模式与后端、@support_torch_compile 动态形状、splitting_ops 分段编译、注意力 custom op 与分段 CUDA Graph；CompilationMode 静态定义与硬件无关（claim scope any），其余实现与硬件/运行支持范围保持 unknown。
tags:
- task.implementation
- task.lookup
- topic.compilation
- topic.graph_execution
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: upstream-doc-cache
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L10-L36
  locator: docs/design/torch_compile.md#L10-L36
  role: primary
- key: upstream-doc-dynamic
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L38-L139
  locator: docs/design/torch_compile.md#L38-L139
  role: primary
- key: upstream-doc-graph
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L173-L223
  locator: docs/design/torch_compile.md#L173-L223
  role: primary
- key: upstream-doc-cudagraph
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L248-L285
  locator: docs/design/torch_compile.md#L248-L285
  role: primary
- key: upstream-compile-mode
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L36-L49
  locator: vllm/config/compilation.py#L36-L49
  role: implementation
- key: upstream-compile-config
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L553-L652
  locator: vllm/config/compilation.py#L553-L652
  role: implementation
- key: upstream-cudagraph-mode
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L163-L211
  locator: vllm/config/compilation.py#L163-L211
  role: implementation
- key: upstream-cudagraph-config
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L752-L787
  locator: vllm/config/compilation.py#L752-L787
  role: implementation
- key: upstream-dynamic-config
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L451-L483
  locator: vllm/config/compilation.py#L451-L483
  role: implementation
- key: upstream-compile-sizes
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L720-L738
  locator: vllm/config/compilation.py#L720-L738
  role: implementation
- key: upstream-cudagraph-sizes
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L804-L814
  locator: vllm/config/compilation.py#L804-L814
  role: implementation
- key: upstream-decorator
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/decorators.py#L118-L203
  locator: vllm/compilation/decorators.py#L118-L203
  role: implementation
- key: upstream-decorator-mark
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/decorators.py#L599-L622
  locator: vllm/compilation/decorators.py#L599-L622
  role: implementation
- key: upstream-compiler-make
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L100-L125
  locator: vllm/compilation/backends.py#L100-L125
  role: implementation
- key: upstream-split-graph
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L575-L647
  locator: vllm/compilation/backends.py#L575-L647
  role: implementation
- key: upstream-vllm-backend
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L825-L835
  locator: vllm/compilation/backends.py#L825-L835
  role: implementation
- key: upstream-backend-call
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L1172-L1230
  locator: vllm/compilation/backends.py#L1172-L1230
  role: implementation
- key: upstream-piecewise-interp
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L653-L796
  locator: vllm/compilation/backends.py#L653-L796
  role: implementation
- key: upstream-piecewise-backend
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/piecewise_backend.py#L86-L119
  locator: vllm/compilation/piecewise_backend.py#L86-L119
  role: implementation
- key: upstream-attention-op
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/model_executor/layers/attention/attention.py#L830-L874
  locator: vllm/model_executor/layers/attention/attention.py#L830-L874
  role: implementation
- key: upstream-compile-cache-code
  snapshot: upstream-vllm-a19af6de
  resource: https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L1044-L1111
  locator: vllm/compilation/backends.py#L1044-L1111
  role: implementation
aliases:
- upstream vLLM torch.compile
- vllm torch compile integration
- vllm compilation config
- VllmBackend piecewise
- CompilationMode
- vllm CompilationMode
- VLLM_COMPILE
- 上游 vLLM torch.compile
- vLLM 如何使用 torch.compile
- vllm compilation mode
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: upstream-compile-modes
  kind: code
  section: 编译模式、后端与配置
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-compile-mode
  - upstream-compile-config
  - upstream-compiler-make
  locator: vllm/config/compilation.py#L40-L49,L553-L652; vllm/compilation/backends.py#L100-L125
  note: 上游 vLLM a19af6de 的 CompilationMode 枚举为 0 NONE、1 STOCK_TORCH_COMPILE、2 DYNAMO_TRACE_ONCE、3 VLLM_COMPILE；CompilationConfig.mode=None 时 V1 引擎默认选 3。backend 默认空串使用 inductor（CUDA-alike），也可为 eager 或全限定名自定义 backend（make_compiler 按字符串分支）；custom_ops 默认在 Inductor 编译时禁用自定义 op、由 Inductor 生成融合 Triton kernel，支持 all/none/+op/-op；splitting_ops 默认 attention ops，空列表 [] 不排除算子（适合 full cudagraph），use_inductor_graph_partition 为 True 时改为 Inductor codegen 阶段分区。
- id: upstream-model-decorator
  kind: code
  section: 模型接入与动态形状
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-decorator
  - upstream-decorator-mark
  - upstream-dynamic-config
  - upstream-doc-dynamic
  locator: vllm/compilation/decorators.py#L118-L203,L599-L622; vllm/config/compilation.py#L451-L483; docs/design/torch_compile.md#L38-L139
  note: 模型类用 @support_torch_compile(dynamic_arg_dims=..., mark_unbacked_dims=..., enable_if=..., is_encoder=..., use_aot_compile=...) 接入；dynamic_arg_dims 为 None 时按 forward 注解推断（torch.Tensor/Optional[torch.Tensor] 第 0 维、IntermediateTensors 内全部张量第 0 维），推断为空报 ValueError；首次编译前用 _mark_dynamic_inputs 标动态输入（forward_context 的 padding mask 也 mark_dynamic dim 0）；DynamicShapesType 支持 BACKED（默认）、UNBACKED、BACKED_SIZE_OBLIVIOUS；文档说明 vLLM 需处理 backed/unbacked 形状与 guard 丢弃，并给出三种模式权衡。
- id: upstream-piecewise-split
  kind: code
  section: 图切分、分段编译与注意力 custom op
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-doc-graph
  - upstream-attention-op
  - upstream-vllm-backend
  - upstream-split-graph
  - upstream-backend-call
  - upstream-piecewise-interp
  - upstream-piecewise-backend
  locator: docs/design/torch_compile.md#L173-L223; vllm/model_executor/layers/attention/attention.py#L830-L874; vllm/compilation/backends.py#L575-L647,L653-L796,L825-L835,L1172-L1230; vllm/compilation/piecewise_backend.py#L86-L119
  note: 上游把 attention 包成 torch custom op vllm::unified_attention_with_output（direct_register_custom_op，mutates_args=["output","output_block_scale"]），Dynamo 不窥探内部从而把模型捕成整图；VllmBackend 在 VLLM_COMPILE 模式下按 splitting_ops（默认 attention）split_graph 切分 FX 图并保持顺序，PiecewiseCompileInterpreter 对非 splitting 子图创建 PiecewiseBackend 并在返回 callable 前预编译所有 range，piecewise 模式可再包 CUDAGraphWrapper；文档解释一般子图 3 类（首层前、中间层、末层后）与 Inductor 按符号形状/compile_sizes 编译。
- id: upstream-cudagraph-cache
  kind: doc
  section: 编译缓存与 CUDA Graph
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-doc-cache
  - upstream-doc-cudagraph
  - upstream-cudagraph-mode
  - upstream-cudagraph-config
  - upstream-compile-sizes
  - upstream-cudagraph-sizes
  - upstream-compile-cache-code
  locator: docs/design/torch_compile.md#L10-L36,L248-L285; vllm/config/compilation.py#L163-L211,L752-L787,L720-L738,L804-L814; vllm/compilation/backends.py#L1044-L1111
  note: 编译缓存目录由 env/config/compiler/traced files 等因子 hash 决定，默认启用，VLLM_DISABLE_COMPILE_CACHE=1 关闭；文档强调所有编译在服务请求前完成，避免请求触发新编译；CUDAGraphMode 定义 NONE/PIECEWISE/FULL/FULL_DECODE_ONLY/FULL_AND_PIECEWISE（V1 默认 FULL_AND_PIECEWISE），PIECEWISE 仅捕获 splitting 边界之间子图、attention 留 eager，FULL 用于兼容后端；compile_sizes 控制 Inductor 静态尺寸，cudagraph_capture_sizes 控制图捕获尺寸，两者独立。
- id: upstream-scope-boundary
  kind: doc
  section: 适用范围与边界
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: unknown
  evidence:
  - upstream-doc-graph
  - upstream-doc-cudagraph
  locator: docs/design/torch_compile.md#L173-L223,L248-L285
  note: 仅固定上游 vllm-project/vllm checkout a19af6de（2026-11-26）源码/设计文档事实；不覆盖 vLLM-MetaX fork 2b99eff7 的配置改写与插件补丁。本卡实现/硬件/运行范围保持 unknown，未在 MACA 或任何 GPU 上运行验证；新增 CompilationMode 静态接口定义 claim 为 platforms:any，只复述源码枚举常量，不扩大硬件支持或可运行性结论。
- id: upstream-compilation-mode-interface
  kind: declaration
  section: 静态接口定义：CompilationMode
  scope:
    framework: vllm
    commit: a19af6de9bc25bc2128e8c0e687e44fc28f329b4
    platforms: any
  evidence:
  - upstream-compile-mode
  locator: vllm/config/compilation.py#L36-L49
  note: 上游 vLLM a19af6de 的 CompilationMode(enum.IntEnum) 静态接口定义：NONE = 0、STOCK_TORCH_COMPILE = 1、DYNAMO_TRACE_ONCE = 2、VLLM_COMPILE = 3；枚举 docstring 给出各档含义（不编译、标准 torch.compile、单次 Dynamo trace、vLLM 自定义 Inductor backend）。本 claim 仅复述源码枚举名称、数值与静态说明，与硬件型号/设备能力/可运行性无关，不声明在 MACA/C500/C550 上支持或运行结果。
---
## 编译模式、后端与配置

本卡固定来源为上游 `vllm-project/vllm` 本地只读 checkout 的 HEAD 提交 `a19af6de9bc25bc2128e8c0e687e44fc28f329b4`（2026-11-26），不是 `vLLM-MetaX` fork 提交 `2b99eff7`。平台范围分两层：`CompilationMode` 枚举的静态接口定义 claim 为 `platforms: any`（仅源码常量，与硬件无关）；其余编译实现、运行行为与硬件/设备支持范围保持 `platforms: unknown`，不声明 MACA/C500/C550 支持或可运行性。上游 `CompilationMode` 定义四档（[compilation.py:36-49](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L36-L49)）：

| 值 | 名称 | 含义 |
| --- | --- | --- |
| 0 | `NONE` | 不编译，模型完全 eager 运行 |
| 1 | `STOCK_TORCH_COMPILE` | 标准 `torch.compile` 流程 |
| 2 | `DYNAMO_TRACE_ONCE` | 单次 Dynamo trace，移除 guard 避免重编译 |
| 3 | `VLLM_COMPILE` | vLLM 自定义 Inductor backend：缓存、分段编译、形状特化与自定义 pass |

`CompilationConfig.mode=None` 时 V1 引擎默认选 3；`backend` 默认空串在 CUDA-alike 平台使用 `"inductor"`，也可为 `"eager"` 或限定名自定义 backend；`VllmBackend` 另经 `make_compiler` 按 backend 字符串选择 `InductorStandaloneAdaptor`/`InductorAdaptor`/`EagerAdaptor` 或 `current_platform.get_compile_backend()`（[compilation.py:565-652](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L565-L652)、[backends.py:100-125](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L100-L125)）。`custom_ops` 支持 `all`/`none`/`+op`/`-op`，默认在 Inductor 编译时禁用自定义 op 并由 Inductor 生成融合 kernel。`splitting_ops` 默认是 attention ops；设为 `[]` 表示不排除算子（适合 full CUDA Graph）；`use_inductor_graph_partition=True` 时改为在 Inductor codegen 后分区。

## 静态接口定义：CompilationMode

上游 `a19af6de` 的 `vllm/config/compilation.py:36-49` 静态定义 `class CompilationMode(enum.IntEnum)`：`NONE = 0`、`STOCK_TORCH_COMPILE = 1`、`DYNAMO_TRACE_ONCE = 2`、`VLLM_COMPILE = 3`；对应 docstring 分别说明“不编译、完全 eager”“标准 torch.compile”“单次 Dynamo trace 避免重编译”“vLLM 自定义 Inductor backend（缓存、分段编译、形状特化、自定义 pass）”（[compilation.py:36-49](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L36-L49)）。

该 claim 只覆盖上述静态枚举接口定义（与硬件型号、设备能力、可运行性和性能无关）；不扩大本卡其他实现/硬件 claim 的 `unknown` 范围，也不证明这些模式的实现在任何硬件上可运行。

## 模型接入与动态形状

模型类通过 `@support_torch_compile(dynamic_arg_dims=..., mark_unbacked_dims=..., enable_if=..., is_encoder=..., use_aot_compile=...)` 接入（[decorators.py:118-203](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/decorators.py#L118-L203)）：

- `dynamic_arg_dims=None` 时按 `forward` 类型注解推断：`torch.Tensor` / `Optional[torch.Tensor]` 标第 0 维，`IntermediateTensors` 标内部全部张量第 0 维；推断结果为空则要求显式传入，否则抛 `ValueError`。
- 首次编译前 `_mark_dynamic_inputs` 按 `DynamicShapesType` 标记输入；通过 forward context 进入的 padding mask 也会 `torch._dynamo.mark_dynamic(..., 0)`（[decorators.py:599-622](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/decorators.py#L599-L622)）。
- `DynamicShapesType` 支持 `BACKED`（默认，PyTorch 行为可能加 guard）、`UNBACKED`（不保证加 guard、最保守但可能数据依赖报错）、`BACKED_SIZE_OBLIVIOUS`（实验性折中）（[compilation.py:451-483](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L451-L483)）；设计文档解释 vLLM 对 guard 的处理及三种模式权衡（[torch_compile.md:38-139](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L38-L139)）。

## 图切分、分段编译与注意力 custom op

- **注意力 custom op**：上游把注意力整体包成 `torch.ops.vllm.unified_attention_with_output`，`direct_register_custom_op` 注册时声明 `mutates_args=["output","output_block_scale"]`，Dynamo 将其视为不透明算子，因此仍可把模型捕成整图（[attention.py:830-874](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/model_executor/layers/attention/attention.py#L830-L874)、[torch_compile.md:173-186](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L173-L223)）。这与通用 `custom_op + register_fake` 契约的关系见 [PyTorch 自定义算子与 register_fake](../../shared/concepts/graph-compile/custom-op-fake.md)。
- **图切分**：`VllmBackend` 用于 `CompilationMode.VLLM_COMPILE`，职责是切分段图并交给 piecewise backend，同时挂 `PostGradPassManager`（[backends.py:825-835](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L825-L835)）。`split_graph(graph, splitting_ops)` 按 `should_split` 在 splitting op 处切子图并保持原顺序；`VllmBackend.__call__` 在非 `use_inductor_graph_partition` 时用 `splitting_ops` 调 `split_graph`，随后 `PiecewiseCompileInterpreter` 对非 splitting 子图创建 `PiecewiseBackend` 并预编译所有范围，确保返回的 callable 在服务请求前完成编译（[backends.py:575-647](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L575-L647)、[backends.py:1172-1230](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L1172-L1230)）。
- **分段 backend 与捕获包装**：`PiecewiseBackend` 负责按运行时形状选择已编译图/区间（general shape 一次 + `compile_sizes` 指定尺寸）；`PiecewiseCompileInterpreter` 创建后通过 `wrap_with_cudagraph_if_needed` 在启用 piecewise CUDA Graph 时包 `CUDAGraphWrapper`（[piecewise_backend.py:86-119](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/piecewise_backend.py#L86-L119)、[backends.py:653-796](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L653-L796)）。设计文档说明按 attention 切分后得到首段/中间层/末段 3 类子图，可分别由 Inductor 编译并复用缓存（[torch_compile.md:173-223](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L173-L223)）。

## 编译缓存与 CUDA Graph

- **缓存**：编译缓存目录由环境、配置、编译器与 traced files 等因子 hash 生成，默认开启；`VLLM_DISABLE_COMPILE_CACHE=1` 可关闭。上游文档强调所有编译在服务任何请求之前完成，请求不会触发新编译（[torch_compile.md:10-36](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L10-L36)）；代码侧 `VllmBackend.__call__` 计算 env/config/compiler/code hash 并初始化缓存目录（[backends.py:1044-1111](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/compilation/backends.py#L1044-L1111)）。
- **CUDA Graph 模式**：`CUDAGraphMode` 定义 `NONE`、`PIECEWISE`、`FULL`、`FULL_DECODE_ONLY`、`FULL_AND_PIECEWISE`；`CompilationConfig` 文档称 V1 默认 `FULL_AND_PIECEWISE`，piecewise 模式只对 splitting 边界之间的子图捕获 CUDA Graph、attention 留 eager，支持兼容后端的 full graph，且 piecewise CUDA Graph 需要 piecewise compilation（`mode=VLLM_COMPILE` 且非空 `splitting_ops`）（[compilation.py:163-211](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L163-L211)、[compilation.py:752-787](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L752-L787)、[torch_compile.md:248-285](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/docs/design/torch_compile.md#L248-L285)）。
- **尺寸控制**：`compile_sizes`（含 `"cudagraph_capture_sizes"` 占位）控制 Inductor 静态尺寸，`cudagraph_capture_sizes` 控制 CUDA Graph 捕获尺寸；两者用途不同（[compilation.py:720-738](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L720-L738)、[compile_config docstring](https://github.com/vllm-project/vllm/blob/a19af6de9bc25bc2128e8c0e687e44fc28f329b4/vllm/config/compilation.py#L553-L562)）。

## 适用范围与边界

- 仅覆盖上游 `vllm-project/vllm` 提交 `a19af6de9bc25bc2128e8c0e687e44fc28f329b4` 的源码与设计文档；不覆盖 `vLLM-MetaX` fork `2b99eff7` 的 `check_and_update_config`、配置改写、patch 或 MACA allocator。
- 平台范围分层：`CompilationMode` 静态接口定义 claim 为 `platforms: any`（仅源码枚举名称/数值，与硬件无关）；其余编译实现与硬件/运行支持范围保持 `unknown`，不代表 MACA/C500/C550 上支持、可运行性或性能；C500 上的部署行为见 [vLLM-MetaX 平台配置钩子](platform-hooks/platform-config.md)、[插件入口点](plugin-registration/entrypoints.md) 与 [睡眠模式与显存分配器](../concepts/sleep-mode-memory/sleep-and-wake.md)。
- 未运行 vLLM 服务、编译或基准；上游行为随版本变化，引用前请按固定 commit 核对。

## 相关卡片

- [torch.compile 通用机制](../../shared/concepts/graph-compile/torch-compile.md)
- [PyTorch 自定义算子与 register_fake](../../shared/concepts/graph-compile/custom-op-fake.md)
- [SGLang v0522 编译入口与分段后端](../../sglang/guides/torch-compile.md)
- [vLLM-MetaX 插件入口点](plugin-registration/entrypoints.md)
- [vLLM-MetaX 平台配置钩子](platform-hooks/platform-config.md)
- [vLLM-MetaX 睡眠模式与 allocator](../concepts/sleep-mode-memory/sleep-and-wake.md)
